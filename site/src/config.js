import { studionet } from "genlayer-js/chains";

export const CONTRACT_ADDRESS = "0x87A218d702118B4642EC009779db4aE92A642966";
export const CONTRACT_SHA256 =
  "aa06195854f08d802200a818d95221b5be13a1c54f8389c1b45604d5ad6f025a";
export const NETWORK = studionet;
export const NETWORK_LABEL = "GenLayer Studionet (chain 61999)";
export const EXPLORER_URL = "https://explorer-studio.genlayer.com";

export const SEEDED_CHARACTERS = [
  {
    key: "mira",
    label: "Mira (Seeded, Silver Dagger)",
    address: "0xee976736e392e4ce44c9a666d5cca0a06521cba1",
  },
  {
    key: "kael",
    label: "Kael (Seeded, Rogue)",
    address: "0x4aeac2c3205c3fefe9d41e5ff5fed3cd02759a5c",
  },
  {
    key: "orrin",
    label: "Orrin (Seeded, Warrior)",
    address: "0xc38c3ab70ed0f2d84bcb709986de1d653169e0e3",
  },
];

export const ARCHIVED_SILVER_DAGGER_PROOF = {
  contract: "0xeDA0bac146eCD6191DaA0d76bb558fca5b8D5e66",
  item_id: "item:000007",
  earned_campaign: "campaign:1",
  earned_ruling: "ruling:000036",
  earned_tx: "0xbbef3afa75e63cfa",
  used_campaign: "campaign:2",
  used_rulings: ["ruling:000038", "ruling:000039"],
  used_tx: "0x4c5822b0d6510ddc",
  note: "Recorded on the archived v1 evidence deploy: Silver Dagger (item:000007) was minted in Campaign 1 and carried into Campaign 2, where validators cited its silver and anti-undead tags against the undead knight.",
};
