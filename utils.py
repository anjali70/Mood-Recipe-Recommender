import requests, random, math
from textblob import TextBlob

DEFAULT_KEYWORDS = {
    "happy": ["cake","ice cream","fruit salad","pancakes","brownies"],
    "sad": ["soup","grilled cheese","hot chocolate","noodles","ramen"],
    "stressed": ["herbal tea","vegetable soup","oatmeal","salad","lentil"],
    "energetic": ["protein smoothie","chicken","granola","wrap","stir fry"]
}

def detect_mood_from_text(text:str) -> str:
    s = TextBlob(text).sentiment.polarity
    if s > 0.35: return "happy"
    if s < -0.35: return "sad"
    # neutral → guess via keywords
    t = text.lower()
    if any(w in t for w in ["tired","overwhelmed","anxious","deadline","exam"]):
        return "stressed"
    if any(w in t for w in ["excited","gym","pump","run","hype"]):
        return "energetic"
    return "stressed"

def smart_keyword_for_mood(user_id:int, mood:str) -> str:
    # starter: fallback to defaults
    return random.choice(DEFAULT_KEYWORDS.get(mood, ["recipe"]))

def cosine_keyword_suggestion(user_id:int, mood:str, base_keyword:str) -> str:
    # lightweight: randomly swap within the mood list to simulate similarity
    cand = list(DEFAULT_KEYWORDS.get(mood, [base_keyword]))
    if base_keyword in cand and len(cand)>1:
        cand.remove(base_keyword)
    return random.choice(cand) if cand else base_keyword

def spoon_complex_search(api_key, keyword, cuisine=None, diet=None, max_time=None,
                         number=9, offset=0):
    params = {
        "query": keyword, "number": number, "offset": offset,
        "addRecipeNutrition": "true", "apiKey": api_key
    }
    if cuisine and cuisine!="any": params["cuisine"] = cuisine
    if diet and diet!="none": params["diet"] = diet
    if max_time: params["maxReadyTime"] = max_time
    url = "https://api.spoonacular.com/recipes/complexSearch"
    data = requests.get(url, params=params).json()
    return data.get("results", [])

def spoon_recipe_info(api_key, recipe_id:int):
    url = f"https://api.spoonacular.com/recipes/{recipe_id}/information"
    params = {"includeNutrition": "true", "apiKey": api_key}
    return requests.get(url, params=params).json()

def extract_nutrition_summary(recipe):
    # safely get calories/protein/carbs/fat from the search response if present
    summary = {}
    nutrients = (recipe.get("nutrition") or {}).get("nutrients") or []
    for n in nutrients:
        nm = n.get("name")
        if nm in ("Calories","Protein","Carbohydrates","Fat"):
            summary[nm] = f"{n.get('amount')} {n.get('unit')}"
    return summary
