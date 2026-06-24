from flask import Flask, render_template, request
import pickle
import requests
import pandas as pd

app = Flask(__name__)

movies = pickle.load(open('model/movies_list.pkl', 'rb'))
similarity = pickle.load(open('model/similarity.pkl', 'rb'))


session = requests.Session()


poster_cache = {}


DEFAULT_POSTER = "https://via.placeholder.com/500x750?text=No+Image"

def fetchPoster(movie_id):
    if movie_id in poster_cache:
        return poster_cache[movie_id]
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=bc70c2dda99c3887b43749d091aede16&language=en-US"
        headers = {
            "accept": "application/json",
            "Authorization": "Bearer eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiJiYzcwYzJkZGE5OWMzODg3YjQzNzQ5ZDA5MWFlZGUxNiIsIm5iZiI6MTc0NTUxNTY5NS45NDQsInN1YiI6IjY4MGE3NGFmMjcxZWNiM2FlMDhhMjhlNiIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ._cBt6ijeY91hxTJdtOesq5wGBkjSmhOzZ9OkvStdMKg"
        }
        response = session.get(url, headers=headers, timeout=4)
        if response.status_code == 200:
            data = response.json()
            poster_path = data.get('poster_path')
            movie_name = data.get('original_title', "Unknown")
            m_id = data.get('id')
            imdb_id = data.get('imdb_id')
            full_poster_url = "https://image.tmdb.org/t/p/w500/" + poster_path if poster_path else DEFAULT_POSTER
            poster_cache[movie_id] = [full_poster_url, movie_name, m_id, imdb_id]
            return poster_cache[movie_id]
    except Exception as e:
        print(f"Error fetching poster for {movie_id}: {e}")

    poster_cache[movie_id] = [DEFAULT_POSTER, "Unknown", movie_id, None]
    return poster_cache[movie_id]

def get_recommend(movie):
    recommend_movies_poster = []
    recommend_movies_name = []
    recommend_movies_tmdb_id = []
    recommend_movies_imdb_id = []
    try:
        if movie not in movies['title'].values:
            return [], [], [], []
        
        index = movies[movies['title'] == movie].index[0]
        distance = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
        
        for i in distance[0:16]: 
            movie_id = movies.iloc[i[0]].id
            movie_detail = fetchPoster(movie_id)
            recommend_movies_poster.append(movie_detail[0])
            recommend_movies_name.append(movie_detail[1])
            recommend_movies_tmdb_id.append(movie_detail[2])
            recommend_movies_imdb_id.append(movie_detail[3])
    except Exception as e:
        print(f"Error in get_recommend: {e}")

    return recommend_movies_name, recommend_movies_poster, recommend_movies_tmdb_id, recommend_movies_imdb_id

@app.route('/')
def homepage():
    return render_template('index.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/recommend', methods=["GET", "POST"])
def recommend():
    status = False
    movie_list = movies['title'].values.tolist()

    if request.method == 'POST':
        try:
            movie_name = request.form.get('movie_name')
            if movie_name:
                status = True
                recommend_movies_name, recommend_movies_poster, recommend_movies_tmdb_id, recommend_movies_imdb_id = get_recommend(movie_name)
                recommend_movies = zip(recommend_movies_name, recommend_movies_poster, recommend_movies_tmdb_id, recommend_movies_imdb_id)
                return render_template('predict.html', movie_data=recommend_movies, movie_list=movie_list, status=status)
        except Exception as e:
            print(f"Error in POST recommend: {e}")

    recommend_movies_poster = []
    recommend_movies_name = []
    recommend_movies_tmdb_id = []
    recommend_movies_imdb_id = []

    for i in range(15):
        try:
            movie_id = movies.iloc[i].id
            movie_detail = fetchPoster(movie_id)
            recommend_movies_poster.append(movie_detail[0])
            recommend_movies_name.append(movie_detail[1])
            recommend_movies_tmdb_id.append(movie_detail[2])
            recommend_movies_imdb_id.append(movie_detail[3])
        except Exception as e:
            print(f"Error loading top movies: {e}")

    popular_movies = zip(recommend_movies_name, recommend_movies_poster, recommend_movies_tmdb_id, recommend_movies_imdb_id)

    return render_template('predict.html', movie_list=movie_list, status=status, popular_movies=popular_movies)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
