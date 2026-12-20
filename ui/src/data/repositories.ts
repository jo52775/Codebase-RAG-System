/** This application repository. The navbar footer always links here. */
export const thisRepository = {
  name: 'Codebase-RAG-System',
  githubUrl: 'https://github.com/jo52775/Codebase-RAG-System',
}

export function displayGithubUrl(url: string): string {
  return url.replace(/^https?:\/\//, '').replace(/\/$/, '')
}
