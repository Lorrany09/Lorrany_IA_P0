def montar_requisicao(config: dict, comentario: str) -> dict:
    url = config["base_url"].rstrip("/") + "/" + config["path"].lstrip("/")
    headers = {"Authorization": f"Bearer {config['api_key']}"}
    body = {
        "model": config["modelo"],
        "messages": [
            {"role": "system", "content": config["prompt"]},
            {"role": "user", "content": comentario},
        ],
        "temperature": config["temperatura"],
        "max_tokens": config["maximo_token"],
    }
    return {"url": url, "headers": headers, "json": body}