GLOSSARY = {
    "artificial intelligence": "AI is the field of building systems that perform tasks associated with human intelligence.",
    "machine learning": "Machine learning is a branch of AI in which systems learn patterns from data.",
    "natural language processing": "NLP enables computers to process and generate human language.",
    "large language model": "An LLM is a neural model trained on large text datasets to understand and generate language.",
    "retrieval augmented generation": "RAG retrieves relevant external information and supplies it as context to a generative model.",
    "api": "An API is a defined way for software components to communicate.",
    "microservice": "A microservice is a small, independently deployable service focused on a specific capability.",
    "automation": "Automation uses software to execute tasks or workflows with reduced manual effort.",
    "cloud computing": "Cloud computing provides computing resources over a network.",
    "cybersecurity": "Cybersecurity protects systems, networks, and data from digital attacks.",
}

def retrieve_glossary(text: str):
    lowered = text.lower()
    return [{"term": term, "definition": definition}
            for term, definition in GLOSSARY.items() if term in lowered][:5]
