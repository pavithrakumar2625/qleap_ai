import { useEffect, useState } from "react";

import { getKnowledgeBaseArticle, getKnowledgeBaseArticles } from "./lib/api";
import type { KnowledgeBaseArticle } from "./lib/types";

export default function App() {
  const [articles, setArticles] = useState<KnowledgeBaseArticle[]>([]);
  const [selected, setSelected] = useState<KnowledgeBaseArticle | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const list = await getKnowledgeBaseArticles();
        setArticles(list);
        if (list[0]) setSelected(await getKnowledgeBaseArticle(list[0].slug));
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unable to load the QLEAP portal.");
      } finally {
        setLoading(false);
      }
    }
    void load();
  }, []);

  async function openArticle(slug: string) {
    setSelected(await getKnowledgeBaseArticle(slug));
  }

  return (
    <div className="portal-shell">
      <section className="portal-hero">
        <div>
          <span className="eyebrow">QLEAP Help Portal</span>
          <h1>Help customers solve issues fast, then route complex cases into QLEAP support workflows.</h1>
          <p>The public portal closes the loop between self-service help and live support, aligned with the product brief.</p>
        </div>
        <a className="primary-link" href="http://127.0.0.1:9010/widget/">Open Widget Preview</a>
      </section>

      {loading && <section className="panel">Loading portal content...</section>}
      {error && <section className="panel error">{error}</section>}

      {!loading && (
        <div className="portal-grid">
          <section className="panel">
            <div className="panel-header"><div><h2>Articles</h2><p>Knowledge-base content served from the API.</p></div></div>
            <div className="article-list">
              {articles.map((article) => (
                <button key={article.id} type="button" className={selected?.slug === article.slug ? "article-card active" : "article-card"} onClick={() => void openArticle(article.slug)}>
                  <strong>{article.title}</strong>
                  <span>{article.category}</span>
                  <p>{article.excerpt}</p>
                </button>
              ))}
            </div>
          </section>

          <section className="panel article-panel">
            {selected ? (
              <>
                <div className="panel-header"><div><h2>{selected.title}</h2><p>{selected.category}</p></div><span className="badge">{selected.slug}</span></div>
                {selected.body.split(". ").map((paragraph) => <p key={paragraph}>{paragraph.trim().endsWith(".") ? paragraph.trim() : `${paragraph.trim()}.`}</p>)}
                <div className="cta-strip">
                  <div><strong>Still blocked?</strong><span>Send a support request, bug, or feedback item through the widget.</span></div>
                  <a className="primary-link" href="http://127.0.0.1:9010/widget/">Launch Widget</a>
                </div>
              </>
            ) : <p>Select an article to read the full entry.</p>}
          </section>
        </div>
      )}
    </div>
  );
}
