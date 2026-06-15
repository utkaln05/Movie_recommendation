import ast
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel


def _safe_literal_eval(x):
    try:
        return ast.literal_eval(x)
    except Exception:
        return []


class Recommender:
    def __init__(self, movies_csv="tmdb_5000_movies.csv", credits_csv="tmdb_5000_credits.csv"):
        self.movies_csv = movies_csv
        self.credits_csv = credits_csv
        self.movies = None
        self.cosine_sim = None
        self.indices = None
        self._build()

    def _build(self):
        movies = pd.read_csv(self.movies_csv)
        credits = pd.read_csv(self.credits_csv)

        # merge on title with some tolerance: the dataset uses titles that generally match
        credits = credits.rename(columns={"title": "title_credits"})
        df = movies.merge(credits, left_on="title", right_on="title_credits", how="left")

        df['genres'] = df['genres'].fillna('[]').apply(_safe_literal_eval).apply(lambda x: ' '.join([d['name'].replace(' ', '') for d in x]))
        df['keywords'] = df['keywords'].fillna('[]').apply(_safe_literal_eval).apply(lambda x: ' '.join([d['name'].replace(' ', '') for d in x]))
        df['cast'] = df['cast'].fillna('[]').apply(_safe_literal_eval).apply(lambda x: ' '.join([d['name'].replace(' ', '') for d in x[:5]]))
        df['crew'] = df['crew'].fillna('[]').apply(_safe_literal_eval).apply(lambda x: ' '.join([d['name'].replace(' ', '') for d in x if d.get('job') == 'Director']))

        # Combine features
        df['combined'] = (df['genres'] + ' ' + df['keywords'] + ' ' + df['cast'] + ' ' + df['crew'] + ' ' + df['overview'].fillna(''))

        # TF-IDF on combined
        tfidf = TfidfVectorizer(stop_words='english', max_features=20000)
        tfidf_matrix = tfidf.fit_transform(df['combined'])

        cosine_sim = linear_kernel(tfidf_matrix, tfidf_matrix)

        # store
        self.movies = df.reset_index()
        self.cosine_sim = cosine_sim
        self.indices = pd.Series(self.movies.index, index=self.movies['title']).drop_duplicates()

    def get_recommendations(self, title, top_n=10):
        if title not in self.indices:
            # try case-insensitive match
            matches = [t for t in self.indices.index if t.lower() == title.lower()]
            if not matches:
                return pd.DataFrame()
            title = matches[0]

        idx = self.indices[title]
        sim_scores = list(enumerate(self.cosine_sim[idx]))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        sim_scores = sim_scores[1: top_n+1]
        movie_indices = [i[0] for i in sim_scores]
        cols = ['title', 'vote_average', 'vote_count', 'overview', 'poster_path', 'id']
        avail = [c for c in cols if c in self.movies.columns]
        results = self.movies.loc[movie_indices, avail].copy()
        results['score'] = [s for (_, s) in sim_scores]
        return results.reset_index(drop=True)


if __name__ == '__main__':
    r = Recommender()
    res = r.get_recommendations('The Godfather', top_n=5)
    print(res[['title','score']])
