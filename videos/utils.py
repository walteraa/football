import requests
from bs4 import BeautifulSoup

def get_match_statistics(match_id):
    api_url = f"https://api.sofascore.com/api/v1/event/{match_id}/statistics"
    resp = requests.get(api_url)
    stats = resp.json().get('statistics', [])
    heatmap_url = f"https://www.sofascore.com/event/{match_id}/attack-map"
    heatmap_resp = requests.get(heatmap_url)
    heatmap_path = f'media/heatmaps/heatmap_{match_id}.png'
    with open(heatmap_path, 'wb') as f:
        f.write(heatmap_resp.content)
    return stats, heatmap_path

def get_news_headlines(query):
    url = f"https://news.google.com/search?q={query}+futebol"
    resp = requests.get(url)
    soup = BeautifulSoup(resp.text, 'html.parser')
    headlines = [item.get_text() for item in soup.select('article h3')][:5]
    return headlines

def query_local_llm(prompt, model='llama3', max_tokens=800):
    import ollama
    response = ollama.chat(
        model=model,
        messages=[
            {"role": "system", "content": "You are Professor Pardal, a humorous football tactical analyst."},
            {"role": "user", "content": prompt}
        ],
        options={"num_ctx": max_tokens}
    )
    return response['message']['content']

