
import streamlit as st
from google import genai

st.set_page_config(page_title="Fasiya's Recipe Maker", page_icon="🍲")


@st.cache_resource
def get_client():
    return genai.Client()  # reads GEMINI_API_KEY from your environment


def generate_recipe(ingredients, cuisine, diet, servings):
    """Generate one recipe from the given ingredients."""
    prompt = f"""
    Generate one food recipe using these ingredients: {", ".join(ingredients)}
    Cuisine: {cuisine}
    Diet: {diet}
    Servings: {servings}
    Common pantry items (oil, salt, spices, water) are allowed.
    Give a title, cooking time, ingredient list with quantities and numbered steps.
    """
    response = get_client().models.generate_content(
        model="gemini-3.5-flash-lite", contents=prompt
    )
    return response.text


st.title("🍲 Fasiya's Recipe Maker")
st.write("Tell me what's in your kitchen and I'll suggest a dish.")

with st.form("recipe_form"):
    text = st.text_input("Ingredients (separate with commas)",
                         placeholder="potato, tomato, onion, paneer")
    col1, col2, col3 = st.columns(3)
    cuisine = col1.selectbox("Cuisine", ["Indian", "Italian", "Mexican", "Any"])
    diet = col2.selectbox("Diet", ["Veg", "Non-veg", "Vegan", "Any"])
    servings = col3.number_input("Servings", 1, 12, 2)
    submitted = st.form_submit_button("Get recipe", type="primary")

if submitted:
    ingredients = [i.strip() for i in text.split(",") if i.strip()]
    if not ingredients:
        st.warning("Add at least one ingredient.")
    else:
        try:
            with st.spinner("Cooking up a recipe..."):
                st.session_state.recipe = generate_recipe(
                    ingredients, cuisine, diet, servings
                )
        except Exception as e:
            st.session_state.pop("recipe", None)
            st.error(f"Couldn't get a recipe. Check your API key and internet.\n\n{e}")

if st.session_state.get("recipe"):
    st.markdown(st.session_state.recipe)
    st.download_button("Download recipe", st.session_state.recipe, "recipe.txt")
