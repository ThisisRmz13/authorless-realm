import {
  createAccount,
  createClient,
  generatePrivateKey,
  isSuccessful,
} from "genlayer-js";
import { CONTRACT_ADDRESS, NETWORK } from "./config.js";

const STORAGE_KEY = "authorless_realm_pk_v1";
const PK_RE = /^0x[0-9a-fA-F]{64}$/;
const ADDRESS_RE = /^0x[0-9a-fA-F]{40}$/;
const WAIT_RETRIES = 240;

let readClient = null;
let localAccount = null;
let localClient = null;
let walletAddress = "";
let walletClient = null;
const rulingCache = new Map();
const itemCache = new Map();
const characterCache = new Map();
let worldCache = null;
let cheatLogCache = null;
let canonCache = null;
let rateLimitHandler = null;
let lastReadStartMs = 0;

export function setRateLimitHandler(fn) {
  rateLimitHandler = typeof fn === "function" ? fn : null;
}

export function clearReadCaches() {
  worldCache = null;
  cheatLogCache = null;
  canonCache = null;
  characterCache.clear();
  rulingCache.clear();
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export class NoConsensusError extends Error {
  constructor(txHash = "") {
    super(
      "No consensus: validators did not agree. Nothing changed, no penalty, turn not consumed. Try again."
    );
    this.name = "NoConsensusError";
    this.txHash = txHash;
  }
}

function getReadClient() {
  if (!readClient) {
    readClient = createClient({ chain: NETWORK });
  }
  return readClient;
}

function loadOrCreatePrivateKey() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved && PK_RE.test(saved.trim())) {
      return saved.trim();
    }
  } catch {
    // Ignore storage access errors; fall back to ephemeral key.
  }
  const pk = generatePrivateKey();
  try {
    localStorage.setItem(STORAGE_KEY, pk);
  } catch {
    // Ignore storage write errors.
  }
  return pk;
}

export function getLocalAccount() {
  if (!localAccount) {
    const pk = loadOrCreatePrivateKey();
    localAccount = createAccount(pk);
    localAccount._pk = pk;
  }
  return localAccount;
}

export function exportLocalKeyPayload() {
  const acc = getLocalAccount();
  return {
    network: "studionet",
    contract: CONTRACT_ADDRESS,
    address: acc.address,
    privateKey: acc._pk,
    warning: "Keep this file private. Losing this key loses access to your character.",
  };
}

export function importLocalPrivateKey(input) {
  let pk = String(input || "").trim();
  if (pk.startsWith("{")) {
    const parsed = JSON.parse(pk);
    pk = String(parsed.privateKey || "").trim();
  }
  if (!PK_RE.test(pk)) {
    throw new Error("Invalid private key. Expected 0x followed by 64 hex characters.");
  }
  localAccount = createAccount(pk);
  localAccount._pk = pk;
  localClient = null;
  try {
    localStorage.setItem(STORAGE_KEY, pk);
  } catch {
    // Ignore storage errors.
  }
  return localAccount.address;
}

export function rotateLocalKey() {
  const pk = generatePrivateKey();
  localAccount = createAccount(pk);
  localAccount._pk = pk;
  localClient = null;
  try {
    localStorage.setItem(STORAGE_KEY, pk);
  } catch {
    // Ignore storage errors.
  }
  return localAccount.address;
}

export function usingWallet() {
  return walletAddress !== "";
}

export function activeAddress() {
  return walletAddress || getLocalAccount().address;
}

export async function connectWallet() {
  if (!window.ethereum) {
    throw new Error("No browser wallet extension found. Keep using the Studio wallet instead.");
  }
  const accounts = await window.ethereum.request({ method: "eth_requestAccounts" });
  const addr = Array.isArray(accounts) ? String(accounts[0] || "") : "";
  if (!ADDRESS_RE.test(addr)) {
    throw new Error("Wallet did not return a valid address.");
  }
  const chainIdHex = `0x${Number(NETWORK.id).toString(16)}`;
  try {
    const currentChain = await window.ethereum.request({ method: "eth_chainId" });
    if (String(currentChain || "").toLowerCase() !== chainIdHex.toLowerCase()) {
      try {
        await window.ethereum.request({
          method: "wallet_switchEthereumChain",
          params: [{ chainId: chainIdHex }],
        });
      } catch (switchErr) {
        if (switchErr?.code === 4001) {
          throw new Error("Network switch cancelled in wallet.");
        }
        if (switchErr?.code === 4902) {
          await window.ethereum.request({
            method: "wallet_addEthereumChain",
            params: [
              {
                chainId: chainIdHex,
                chainName: NETWORK.name || "GenLayer Studionet",
                rpcUrls: NETWORK.rpcUrls?.default?.http || ["https://studio.genlayer.com/api"],
                nativeCurrency: NETWORK.nativeCurrency || { name: "GEN", symbol: "GEN", decimals: 18 },
              },
            ],
          });
        }
      }
    }
  } catch (err) {
    if (err?.code === 4001 || /cancelled/i.test(String(err?.message || ""))) {
      throw new Error("Wallet network approval cancelled.");
    }
  }

  const client = createClient({
    chain: NETWORK,
    account: addr,
    provider: window.ethereum,
  });
  try {
    await client.connect("studionet");
  } catch (err) {
    if (err?.code === 4001) {
      throw new Error("Wallet connection cancelled.");
    }
    const msg = String(err?.message || err || "");
    if (!/snap|wallet_getSnaps|wallet_requestSnaps|unsupported|not found/i.test(msg)) {
      // Allow EIP-1193 wallets without MetaMask Snaps; rethrow unexpected failures.
      if (!/network|chain/i.test(msg)) {
        throw err;
      }
    }
  }
  walletAddress = addr;
  walletClient = client;
  return addr;
}

export function disconnectWallet() {
  walletAddress = "";
  walletClient = null;
  return activeAddress();
}

let walletListenerAttached = false;
export function subscribeWalletChanges(onChange) {
  if (walletListenerAttached || !window.ethereum?.on) return;
  walletListenerAttached = true;
  window.ethereum.on("accountsChanged", (accounts) => {
    if (!walletAddress) return;
    const next = Array.isArray(accounts) ? String(accounts[0] || "") : "";
    if (ADDRESS_RE.test(next)) {
      walletAddress = next;
      walletClient = createClient({
        chain: NETWORK,
        account: next,
        provider: window.ethereum,
      });
    } else {
      disconnectWallet();
    }
    onChange();
  });
}

function getWriteClient() {
  if (walletAddress) {
    if (!walletClient) {
      walletClient = createClient({
        chain: NETWORK,
        account: walletAddress,
        provider: window.ethereum,
      });
    }
    return walletClient;
  }
  if (!localClient) {
    localClient = createClient({
      chain: NETWORK,
      account: getLocalAccount(),
    });
  }
  return localClient;
}

async function readJson(functionName, args = [], retries = 4) {
  for (let attempt = 0; attempt <= retries; attempt += 1) {
    // Space out read requests slightly to stay comfortably below Studionet's 30 req/min limit.
    const now = Date.now();
    const waitMs = Math.max(0, lastReadStartMs + 140 - now);
    lastReadStartMs = now + waitMs;
    if (waitMs > 0) await sleep(waitMs);

    try {
      const raw = await getReadClient().readContract({
        address: CONTRACT_ADDRESS,
        functionName,
        args,
        transactionHashVariant: "latest-nonfinal",
      });
      if (raw === "" || raw === null || raw === undefined) return null;
      if (typeof raw === "object") return raw;
      try {
        return JSON.parse(raw);
      } catch {
        return raw;
      }
    } catch (err) {
      const msg = String(err?.message || err || "");
      const isRateLimit = /429|rate.?limit|too many/i.test(msg) || err?.status === 429;
      const retryable = isRateLimit || /busy|slots|temporarily|network|fetch/i.test(msg);
      if (retryable && attempt < retries) {
        const delayMs = isRateLimit
          ? Math.min(16000, 3000 * (2 ** attempt))
          : 1500 * (attempt + 1);
        if (isRateLimit && rateLimitHandler) {
          rateLimitHandler(
            `Studionet RPC rate limited (30 req/min). Retrying automatically in ${Math.round(delayMs / 1000)}s (${attempt + 1}/${retries})...`
          );
        }
        await sleep(delayMs);
        continue;
      }
      throw err;
    }
  }
  return null;
}

export function rememberItemsFromCharacter(char) {
  for (const it of char?.inventory_details || []) {
    if (it?.item_id) itemCache.set(it.item_id, it);
  }
}

export async function readWorld(force = false) {
  if (!force && worldCache) return worldCache;
  const w = await readJson("get_world", []);
  if (w) worldCache = w;
  return w;
}

export async function readCharacter(address, force = false) {
  if (!address) return null;
  const key = String(address).toLowerCase();
  if (!force && characterCache.has(key)) {
    return characterCache.get(key);
  }
  const char = await readJson("get_character", [key]);
  if (char) rememberItemsFromCharacter(char);
  characterCache.set(key, char || null);
  return char;
}

export async function readRuling(rulingId, force = false) {
  if (!force && rulingCache.has(rulingId)) {
    return rulingCache.get(rulingId);
  }
  const r = await readJson("get_ruling", [rulingId]);
  if (r) rulingCache.set(rulingId, r);
  return r;
}

export async function readRecentRulings(totalCount, limit = 5, forceLatest = false) {
  const total = Math.max(0, Number(totalCount || 0));
  if (!total) return [];
  const start = Math.max(1, total - limit + 1);
  const ids = [];
  for (let i = total; i >= start; i -= 1) {
    ids.push(`ruling:${String(i).padStart(6, "0")}`);
  }

  const results = new Array(ids.length).fill(null);
  let cursor = 0;
  const concurrency = 2;

  async function worker() {
    while (cursor < ids.length) {
      const idx = cursor;
      cursor += 1;
      const rid = ids[idx];
      const shouldForce = forceLatest && idx < 2;
      try {
        results[idx] = await readRuling(rid, shouldForce);
      } catch {
        results[idx] = null;
      }
    }
  }

  await Promise.all([worker(), worker()].slice(0, Math.min(concurrency, ids.length)));
  return results.filter(Boolean);
}

export async function readCheatLog(limit = 50, force = false) {
  if (!force && cheatLogCache) return cheatLogCache;
  const data = await readJson("get_cheat_log", [limit]);
  const arr = Array.isArray(data) ? data : [];
  cheatLogCache = arr;
  return arr;
}

export async function readCanon(limit = 50, force = false) {
  if (!force && canonCache) return canonCache;
  const data = await readJson("get_canon", [limit]);
  const arr = Array.isArray(data) ? data : [];
  canonCache = arr;
  return arr;
}

export async function readItem(itemId) {
  if (!itemId) return null;
  if (itemCache.has(itemId)) return itemCache.get(itemId);
  const item = await readJson("get_item", [itemId]);
  if (item) itemCache.set(itemId, item);
  return item;
}

export async function readGenBalance(address) {
  if (!address) return null;
  const rpcUrl = NETWORK?.rpcUrls?.default?.http?.[0];
  if (!rpcUrl) return null;
  try {
    const resp = await fetch(rpcUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        jsonrpc: "2.0",
        id: 1,
        method: "eth_getBalance",
        params: [address, "latest"],
      }),
    });
    const data = await resp.json();
    if (!data?.result) return null;
    const wei = BigInt(data.result);
    const whole = wei / 1000000000000000000n;
    const frac = (wei % 1000000000000000000n) / 100000000000000n;
    const formatted = `${whole}.${String(frac).padStart(4, "0")}`;
    return { wei, isZero: wei === 0n, formatted };
  } catch {
    return null;
  }
}

export async function previewClampLive(proposalObj) {
  return await readJson("preview_clamp", [JSON.stringify(proposalObj)]);
}

const CONSENSUS_RESULTS = {
  "0": "IDLE",
  "1": "MAJORITY_AGREE",
  "2": "MAJORITY_DISAGREE",
  "3": "MAJORITY_TIMEOUT",
  "4": "DETERMINISTIC_VIOLATION",
  "5": "NO_MAJORITY",
};

function txStatus(tx) {
  return String(tx?.statusName ?? tx?.status ?? "").toUpperCase();
}

function consensusResult(tx) {
  return String(
    tx?.resultName ?? CONSENSUS_RESULTS[String(tx?.result)] ?? ""
  ).toUpperCase();
}

function extractContractError(tx) {
  const data = tx?.data ?? tx?.result ?? tx?.consensus_data;
  const payload =
    tx?.consensus_data?.leader_receipt?.[0]?.result?.payload ??
    tx?.leader_receipt?.[0]?.result?.payload ??
    data?.payload;
  if (typeof payload === "string" && payload.trim()) return payload.trim();
  return "";
}

function extractContractReturn(tx) {
  const raw =
    tx?.consensus_data?.leader_receipt?.[0]?.result?.payload?.readable ??
    tx?.leader_receipt?.[0]?.result?.payload?.readable ??
    tx?.consensus_data?.leader_receipt?.[0]?.result?.payload ??
    tx?.leader_receipt?.[0]?.result?.payload;
  if (raw === null || raw === undefined) return null;
  let val = raw;
  if (typeof val === "string") {
    try {
      val = JSON.parse(val);
    } catch {
      return { raw: val };
    }
  }
  if (typeof val === "string") {
    try {
      val = JSON.parse(val);
    } catch {
      return { raw: val };
    }
  }
  return typeof val === "object" ? val : { raw: val };
}

async function sendWrite(functionName, args, onStatus = () => {}) {
  const client = getWriteClient();
  const req = {
    address: CONTRACT_ADDRESS,
    functionName,
    args,
  };

  onStatus({ stage: "estimating", text: "Estimating transaction fee on Studionet...", txHash: "" });
  let estimate;
  try {
    estimate = await client.estimateTransactionFeesForWrite(req);
  } catch (err) {
    const msg = String(err?.message || err || "");
    if (/insufficient|balance|funds|revert/i.test(msg)) {
      throw new Error(
        `Transaction could not be sent (${msg}). Make sure your active address holds Studionet GEN for fees or connect a funded wallet.`
      );
    }
    throw err;
  }

  onStatus({
    stage: "sending",
    text: usingWallet()
      ? "Confirm the transaction in your connected wallet..."
      : "Signing transaction with your local browser key...",
    txHash: "",
  });

  const hash = await client.writeContract({
    ...req,
    fees: {
      distribution: estimate.distribution,
      messageAllocations: estimate.messageAllocations,
      feeValue: estimate.feeValue,
    },
  });

  onStatus({
    stage: "waiting",
    text: "Waiting for GenLayer validators (often 30 to 90 seconds, longer when Studionet is congested)...",
    txHash: hash,
  });

  const decided = await client.waitForTransactionReceipt({
    hash,
    waitUntil: "decided",
    retries: WAIT_RETRIES,
    fullTransaction: true,
  });

  const st = txStatus(decided);
  const cr = consensusResult(decided);
  const execErr = extractContractError(decided);

  if (
    st === "UNDETERMINED" ||
    cr === "MAJORITY_DISAGREE" ||
    cr === "NO_MAJORITY"
  ) {
    throw new NoConsensusError(hash);
  }
  if (st !== "ACCEPTED" && st !== "FINALIZED") {
    throw new Error(
      `Transaction did not reach acceptance (status: ${st || "unknown"}, consensus: ${cr || "unknown"}).`
    );
  }
  if (cr && cr !== "MAJORITY_AGREE") {
    throw new Error(
      `Transaction did not achieve majority agreement (consensus: ${cr}).`
    );
  }
  if (!isSuccessful(decided)) {
    throw new Error(
      execErr || `Contract execution rejected the call (tx ${hash}).`
    );
  }

  let finalTx = decided;
  if (st !== "FINALIZED") {
    onStatus({
      stage: "finalizing",
      text: "Consensus accepted. Waiting for finalization so views update...",
      txHash: hash,
    });
    try {
      finalTx = await client.waitForFinalization({
        hash,
        retries: 5,
        fullTransaction: true,
      });
    } catch {
      // Proceed with decided receipt; reads use latest-nonfinal so ACCEPTED state updates immediately.
    }
  }

  clearReadCaches();
  return {
    hash,
    receipt: finalTx,
    returnValue: extractContractReturn(finalTx) || extractContractReturn(decided),
  };
}

export async function createCharacterLive(name, charClass, onStatus) {
  return await sendWrite("create_character", [name, charClass], onStatus);
}

export async function submitActionLive(campaignId, actionText, onStatus) {
  return await sendWrite("submit_action", [campaignId, actionText], onStatus);
}

export async function restLive(onStatus) {
  return await sendWrite("rest", [], onStatus);
}

export async function fileAppealLive(rulingId, grounds, onStatus) {
  return await sendWrite("file_appeal", [rulingId, grounds], onStatus);
}

export async function claimHallOfFameLive(onStatus) {
  return await sendWrite("claim_hall_of_fame", [], onStatus);
}
