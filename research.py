"""Local text retrieval and optional grounded answer generation."""
from pathlib import Path
import json
import os
import urllib.request
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize

ROOT = Path(__file__).resolve().parent

def load_notes():
    return json.loads((ROOT / "data" / "research_notes.json").read_text(encoding="utf-8"))

class ResearchIndex:
    """Hybrid lexical and latent semantic retrieval over source-linked passages."""
    def __init__(self, notes):
        self.notes = notes
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english",
                                          sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform(
            [n["title"] + " " + n["summary"] for n in notes])
        dimensions = min(8, self.matrix.shape[0] - 1, self.matrix.shape[1] - 1)
        self.svd = TruncatedSVD(n_components=dimensions, random_state=42)
        self.vectors = normalize(self.svd.fit_transform(self.matrix))

    def search(self, question, limit=3):
        if not question.strip():
            return []
        query = self.vectorizer.transform([question])
        lexical = cosine_similarity(query, self.matrix)[0]
        if not lexical.any():
            return []
        latent = cosine_similarity(normalize(self.svd.transform(query)), self.vectors)[0]
        scores = 0.8 * lexical + 0.2 * latent
        ranked = sorted(range(len(self.notes)), key=lambda i: scores[i], reverse=True)
        return [(self.notes[i], float(scores[i])) for i in ranked[:limit] if lexical[i] > 0]

def retrieve(question, notes, limit=3):
    return ResearchIndex(notes).search(question, limit)

def attendance_notes(gaps):
    """Create traceable factual passages from the same SQL results shown in the app."""
    url = "https://www.unicef.org/wca/media/8151/file/In-pursuit-of-education-for-all-full-report-EN.pdf"
    notes = []
    for row in gaps.itertuples(index=False):
        figure = "4.5" if row.level == "Primary" else "4.7"
        notes.append({
            "title": f"{row.country} {row.level} attendance gap",
            "summary": (f"In {row.country}, survey {row.survey_year}, adjusted net attendance "
                        f"at {row.level} was {row.with_difficulties:g}% for children with "
                        f"functional difficulties and {row.without_difficulties:g}% without. "
                        f"The gap was {row.gap_pp:g} percentage points."),
            "source": f"UNICEF regional report, Figure {figure}; calculated gap",
            "url": url,
        })
    return notes

def generate_answer(question, matches):
    """Optional OpenAI generation using retrieved summaries. Requires OPENAI_API_KEY."""
    key = os.environ.get("OPENAI_API_KEY")
    if not key or not matches:
        raise ValueError("An API key and matching notes are required.")
    context = "\n".join(f"[{i}] {note['title']}: {note['summary']}"
                        for i, (note, _) in enumerate(matches, 1))
    payload = {
        "model": os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        "messages": [
            {"role": "system", "content": "Answer using only the supplied research notes. Cite claims with [1], [2] etc. Say when evidence is insufficient. Do not give individual medical advice."},
            {"role": "user", "content": f"Research notes:\n{context}\n\nQuestion: {question}"},
        ],
    }
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        result = json.load(response)
    return result["choices"][0]["message"]["content"]
