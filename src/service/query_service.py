import json
import os
import re
import pandas as pd
from openai import OpenAI
import uvicorn
#from src.prompt.natural_graphql import nlp_graphql_conversion_system_prompt
from src.prompt.graphquery_prompt import nlp_to_graphql_system_prompt

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set")
        _client = OpenAI(api_key=api_key)
    return _client


def generate_graph_query(natural_query: str) -> dict:
    client = _get_client()
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": nlp_to_graphql_system_prompt},
            {"role": "user", "content": natural_query},
        ],
        temperature=0,
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content
    return json.loads(content)



def _extract_root_query_name(query: str) -> str | None:
    match = re.search(r"\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*[\({]", str(query))
    return match.group(1) if match else None


def accuracy_calculation():
    excel_path = os.path.join(os.path.dirname(__file__), "..", "score", "answer_accuracy.xlsx")

    df = pd.read_excel(excel_path, sheet_name="Sheet1")
    df["Generated Answer"] = df["Generated Answer"].astype(object)

    for idx, question in df["Question"].astype(str).items():
        result = generate_graph_query(question)
        df.at[idx, "Generated Answer"] = result.get("query")

    df["Label"] = [
        _extract_root_query_name(expected) == _extract_root_query_name(generated)
        for expected, generated in zip(df["Expected Answer"], df["Generated Answer"])
    ]

    df["Score"] = pd.Series(dtype=object)
    df.at[df.index[0], "Score"] = round(df["Label"].mean() * 100, 2)

    df.to_excel(excel_path, sheet_name="Sheet1", index=False)






if __name__ == "__main__":
      
    accuracy_calculation()
    print("file writing commpleed successfully")