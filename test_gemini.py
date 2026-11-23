from model_client.client import generate_response


def main() -> None:
    prompt = "Hi, who are you ?"
    result = generate_response(prompt)

    print("gemini response: ")
    print(result)


if __name__ == "__main__":
    main()
