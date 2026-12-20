import type { RepositoryOption, SuggestedQuery } from '../types'

/**
 * Maps GET /repo onto repositories with nested suggested queries.
 */
export interface RawSuggestedQuery {
  id: string
  repo_id: string
  query_text: string
}

export interface RawRepositoryItem {
  id: string
  name: string
  repo_url: string | null
  root_folder?: string | null
  branch?: string | null
  owner?: string | null
  suggested_queries: RawSuggestedQuery[]
}

export interface RepoListResponse {
  repo_data: RawRepositoryItem[]
}

export function normalizeRepositories(payload: RepoListResponse): RepositoryOption[] {
  const items = Array.isArray(payload?.repo_data) ? payload.repo_data : []

  return items
    .map((item, index) => mapRepository(item, index))
    .filter((repository): repository is RepositoryOption => repository !== null)
}

export function defaultRepositoryId(repositories: RepositoryOption[]): string {
  return (
    repositories.find((repository) => repository.name === 'Codebase-RAG-System')?.id ??
    repositories[0]?.id ??
    ''
  )
}

function mapRepository(item: RawRepositoryItem, index: number): RepositoryOption | null {
  const name = cleanString(item.name)
  if (!name) return null

  const id = cleanString(item.id) ?? `repository-${index}`
  const rawQueries = Array.isArray(item.suggested_queries) ? item.suggested_queries : []

  const suggested_queries = rawQueries
    .map((query, queryIndex) => mapQuery(query, id, queryIndex))
    .filter((query): query is SuggestedQuery => query !== null)

  return {
    id,
    name,
    repo_url: cleanString(item.repo_url) ?? '',
    suggested_queries,
  }
}

function mapQuery(
  query: RawSuggestedQuery,
  repositoryId: string,
  index: number,
): SuggestedQuery | null {
  const text = cleanString(query.query_text)
  if (!text) return null

  return {
    id: cleanString(query.id) ?? `${repositoryId}-query-${index}`,
    repoId: cleanString(query.repo_id) ?? repositoryId,
    text,
  }
}

function cleanString(value: unknown): string | null {
  if (typeof value !== 'string') return null
  const trimmed = value.trim()
  return trimmed.length > 0 ? trimmed : null
}