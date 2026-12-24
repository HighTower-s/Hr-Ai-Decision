// ต้องตรงกับ AnalysisResult ใน app/schemas.py
export type MatchLevel = "strong_match" | "partial_match" | "weak_match";

export type CriterionScore = {
  criterion: string;
  level: number;
  score: number;
  weight: number;
  weighted_score: number;
  reason: string;
  evidence: string[];
  missing: string[];
};

export type AnalysisResult = {
  position: string;
  overall_score: number;
  match_level: MatchLevel;
  breakdown: CriterionScore[];
  education: string;
  strengths: string[];
  gaps: string[];
  summary: string;
  warnings: string[];
};

export type Candidate = {
  id: string;
  file: File;
  status: "queued" | "analyzing" | "done" | "error";
  result?: AnalysisResult;
  error?: string;
};
