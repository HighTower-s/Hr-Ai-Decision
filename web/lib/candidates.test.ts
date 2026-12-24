import assert from "node:assert/strict";
import { test } from "node:test";

import { filterAndSort } from "./candidates.ts";
import type { Candidate, MatchLevel } from "./types.ts";

function done(id: string, score: number, match_level: MatchLevel, tools: number): Candidate {
  const result = { overall_score: score, match_level, breakdown: [{ criterion: "tools", level: tools }] };
  return { id, status: "done", result } as unknown as Candidate;
}

const waiting = { id: "waiting", status: "queued" } as Candidate;
const list = [
  waiting,
  done("weak", 7.5, "weak_match", 2),
  done("strong", 100, "strong_match", 4),
  done("partial", 58.75, "partial_match", 1),
];
const ids = (candidates: Candidate[]) => candidates.map((candidate) => candidate.id);

test("sorts by overall score, highest first, with unfinished files last", () => {
  const sorted = filterAndSort(list, "all", { key: "overall", descending: true });
  assert.deepEqual(ids(sorted), ["strong", "partial", "weak", "waiting"]);
});

test("keeps unfinished files last when sorting lowest first", () => {
  const sorted = filterAndSort(list, "all", { key: "overall", descending: false });
  assert.deepEqual(ids(sorted), ["weak", "partial", "strong", "waiting"]);
});

test("sorts by one criterion", () => {
  const sorted = filterAndSort(list, "all", { key: "tools", descending: true });
  assert.deepEqual(ids(sorted), ["strong", "weak", "partial", "waiting"]);
});

test("filters by match level", () => {
  const filtered = filterAndSort(list, "partial_match", { key: "overall", descending: true });
  assert.deepEqual(ids(filtered), ["partial"]);
});
