import type { CodeChunk, QueryResult } from '../types'

/**
 * Maps a query endpoint response onto `QueryResult`.
 */
export interface RawRetrievedCandidate {
  id: string
  name: string
  fqn: string
  text: string
  score: number
  filename: string
  start_line: number
  end_line: number
  type: string
}

export interface RawRetrievedCandidatesContainer {
  candidates: RawRetrievedCandidate[]
}

export interface QueryResponsePayload {
  llm_output: string
  retrieved_candidates: RawRetrievedCandidatesContainer
  lexemes: string
  vector: number[]
}

export function normalizeQueryResponse(payload: QueryResponsePayload): QueryResult {
  const answer = cleanString(payload?.llm_output)
  const rawCandidates = Array.isArray(payload?.retrieved_candidates?.candidates)
    ? payload.retrieved_candidates.candidates
    : []

  const chunks = rawCandidates
    .map((candidate, index) => mapCandidate(candidate, index))
    .filter((chunk): chunk is CodeChunk => chunk !== null)

  const lexemes = cleanString(payload?.lexemes)
  const vector = isNumericVector(payload?.vector) ? payload?.vector : null

  return {
    answer,
    chunks,
    reranked: null,
    vector: vector,
    lexical: lexemes,
  }
}

function mapCandidate(candidate: RawRetrievedCandidate, index: number): CodeChunk | null {
  const code = cleanString(candidate.text)
  const name = cleanString(candidate.name) ?? cleanString(candidate.fqn)
  if (!name && !code) return null

  const kindText = cleanString(candidate.type)?.toLowerCase() ?? null
  const kind = kindText === 'function' || kindText === 'class' ? kindText : null

  return {
    id: cleanString(candidate.id) ?? `chunk-${index}`,
    name: name ?? 'Untitled chunk',
    filename: cleanString(candidate.filename) ?? 'Unknown file',
    startLine: asFiniteNumber(candidate.start_line),
    endLine: asFiniteNumber(candidate.end_line),
    code: code ?? '',
    kind,
  }
}

function cleanString(value: unknown): string | null {
  if (typeof value !== 'string') return null
  const trimmed = value.trim()
  return trimmed.length > 0 ? trimmed : null
}

function asFiniteNumber(value: unknown): number | null {
  if (typeof value === 'number' && Number.isFinite(value)) return value
  if (typeof value === 'string' && value.trim() && Number.isFinite(Number(value))) {
    return Number(value)
  }
  return null
}

function isNumericVector(vector: unknown): vector is number[] {
  return Array.isArray(vector) && vector.every((item) => asFiniteNumber(item) !== null)
}