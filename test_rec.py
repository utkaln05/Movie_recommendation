from recommender import Recommender

print('Building recommender...')
r = Recommender()
print('Done. Sample recommendations:')
res = r.get_recommendations('The Godfather', top_n=3)
print(res[['title','score']].to_string(index=False))
