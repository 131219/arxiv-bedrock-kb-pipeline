import { useState } from 'react'
import type { FormEvent } from 'react'
import ReactMarkdown from 'react-markdown'
import './App.css'

type Citation = {
  paper_id: string
  arxiv_url: string
  passage: string
}

type ResearchResponse = {
  request_id: string
  question: string
  answer: string
  citations: Citation[]
}

type ErrorResponse = {
  request_id?: string
  error?: {
    code?: string
    message?: string
  }
}

function App() {
  const [question, setQuestion] = useState(
    'What approaches improve transformer attention efficiency?',
  )
  const [maxPapers, setMaxPapers] = useState(5)
  const [accessToken, setAccessToken] = useState('')
  const [result, setResult] = useState<ResearchResponse | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    const trimmedQuestion = question.trim()
    const trimmedToken = accessToken.trim()

    if (!trimmedQuestion) {
      setError('Enter a research question.')
      return
    }

    if (!trimmedToken) {
      setError('Enter a Cognito access token for local development.')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await fetch('/api/v1/research', {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${trimmedToken}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question: trimmedQuestion,
          max_papers: maxPapers,
        }),
      })

      const body = (await response.json()) as ResearchResponse | ErrorResponse

      if (!response.ok) {
        const apiError = body as ErrorResponse
        throw new Error(
          apiError.error?.message ??
            `Research request failed with status ${response.status}.`,
        )
      }

      setResult(body as ResearchResponse)
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : 'Research request failed.',
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">A</div>
          <div>
            <strong>arXiv Research Assistant</strong>
            <span>Evidence-grounded research synthesis</span>
          </div>
        </div>

        <div className="status-badge">
          <span className="status-dot" />
          Bedrock RAG
        </div>
      </header>

      <main>
        <section className="hero-section">
          <p className="eyebrow">RESEARCH ACROSS THOUSANDS OF PAPERS</p>

          <h1>
            Ask research questions.
            <br />
            Get answers grounded in arXiv.
          </h1>

          <p className="hero-copy">
            Semantic retrieval, multi-paper synthesis, and validated citations
            powered by Amazon Bedrock.
          </p>

          <form className="research-form" onSubmit={handleSubmit}>
            <label htmlFor="question">Research question</label>

            <textarea
              id="question"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              rows={4}
              maxLength={2000}
              placeholder="What does the research say about..."
            />

            <div className="form-row">
              <div className="paper-control">
                <label htmlFor="max-papers">Max papers</label>

                <select
                  id="max-papers"
                  value={maxPapers}
                  onChange={(event) =>
                    setMaxPapers(Number(event.target.value))
                  }
                >
                  {[3, 5, 7, 10].map((value) => (
                    <option key={value} value={value}>
                      {value}
                    </option>
                  ))}
                </select>
              </div>

              <button type="submit" disabled={loading}>
                {loading ? 'Researching…' : 'Research'}
              </button>
            </div>

            <details className="dev-auth">
              <summary>Local development authentication</summary>

              <label htmlFor="access-token">Cognito access token</label>

              <input
                id="access-token"
                type="password"
                value={accessToken}
                onChange={(event) => setAccessToken(event.target.value)}
                autoComplete="off"
                placeholder="Paste temporary access token"
              />

              <p>
                Temporary local-development input only. This will be replaced
                by Cognito login.
              </p>
            </details>
          </form>
        </section>

        {error && (
          <section className="error-card">
            <strong>Request failed</strong>
            <p>{error}</p>
          </section>
        )}

        {loading && (
          <section className="loading-card">
            <div className="spinner" />
            <div>
              <strong>Searching the research corpus</strong>
              <p>Retrieving evidence and synthesizing an answer…</p>
            </div>
          </section>
        )}

        {result && (
          <section className="results">
            <div className="answer-panel">
              <div className="section-heading">
                <div>
                  <p className="eyebrow">SYNTHESIZED ANSWER</p>
                  <h2>Research answer</h2>
                </div>

                <span>
                  {result.citations.length}{' '}
                  {result.citations.length === 1 ? 'source' : 'sources'}
                </span>
              </div>

              <div className="answer-text">
                <ReactMarkdown>{result.answer}</ReactMarkdown>
              </div>
            </div>

            <div className="sources-section">
              <div className="section-heading">
                <div>
                  <p className="eyebrow">EVIDENCE</p>
                  <h2>Supporting papers</h2>
                </div>
              </div>

              <div className="citation-grid">
                {result.citations.map((citation, index) => (
                  <article className="citation-card" key={citation.paper_id}>
                    <div className="citation-header">
                      <span>Source {index + 1}</span>
                      <strong>[{citation.paper_id}]</strong>
                    </div>

                    <p>{citation.passage}</p>

                    <a
                      href={citation.arxiv_url}
                      target="_blank"
                      rel="noreferrer"
                    >
                      View paper on arXiv ↗
                    </a>
                  </article>
                ))}
              </div>
            </div>
          </section>
        )}
      </main>

      <footer>
        Built with FastAPI, Amazon Bedrock Knowledge Bases, and validated arXiv
        citations.
      </footer>
    </div>
  )
}

export default App
