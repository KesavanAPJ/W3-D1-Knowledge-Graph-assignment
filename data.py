"""
Sample knowledge for the graph: a small "AI industry" domain.

Each entity has a label (its type) and each fact is a triple:
    (subject, RELATION, object)
"""

# name -> label (node type)
ENTITIES = {
    # People
    "Sam Altman": "Person",
    "Dario Amodei": "Person",
    "Demis Hassabis": "Person",
    "Geoffrey Hinton": "Person",
    "Yann LeCun": "Person",
    "Ilya Sutskever": "Person",
    # Organizations
    "OpenAI": "Organization",
    "Anthropic": "Organization",
    "Google DeepMind": "Organization",
    "Meta": "Organization",
    "Microsoft": "Organization",
    "University of Toronto": "Organization",
    # Products / models
    "ChatGPT": "Product",
    "Claude": "Product",
    "Gemini": "Product",
    "Llama": "Product",
    "AlphaFold": "Product",
    # Concepts / fields
    "Deep Learning": "Concept",
    "Large Language Models": "Concept",
    "Protein Folding": "Concept",
    "AI Safety": "Concept",
    # Places
    "San Francisco": "Location",
    "London": "Location",
}

# (subject, relation, object)
TRIPLES = [
    ("Sam Altman", "CEO_OF", "OpenAI"),
    ("Dario Amodei", "CEO_OF", "Anthropic"),
    ("Demis Hassabis", "CEO_OF", "Google DeepMind"),
    ("Yann LeCun", "WORKED_AT", "Meta"),
    ("Geoffrey Hinton", "WORKED_AT", "University of Toronto"),
    ("Ilya Sutskever", "STUDIED_UNDER", "Geoffrey Hinton"),
    ("Ilya Sutskever", "CO_FOUNDED", "OpenAI"),
    ("Dario Amodei", "WORKED_AT", "OpenAI"),
    ("OpenAI", "DEVELOPED", "ChatGPT"),
    ("Anthropic", "DEVELOPED", "Claude"),
    ("Google DeepMind", "DEVELOPED", "Gemini"),
    ("Google DeepMind", "DEVELOPED", "AlphaFold"),
    ("Meta", "DEVELOPED", "Llama"),
    ("Microsoft", "INVESTED_IN", "OpenAI"),
    ("ChatGPT", "IS_A", "Large Language Models"),
    ("Claude", "IS_A", "Large Language Models"),
    ("Gemini", "IS_A", "Large Language Models"),
    ("Llama", "IS_A", "Large Language Models"),
    ("AlphaFold", "SOLVES", "Protein Folding"),
    ("Large Language Models", "BASED_ON", "Deep Learning"),
    ("Geoffrey Hinton", "PIONEERED", "Deep Learning"),
    ("Yann LeCun", "PIONEERED", "Deep Learning"),
    ("Anthropic", "FOCUSES_ON", "AI Safety"),
    ("Geoffrey Hinton", "ADVOCATES", "AI Safety"),
    ("OpenAI", "HEADQUARTERED_IN", "San Francisco"),
    ("Anthropic", "HEADQUARTERED_IN", "San Francisco"),
    ("Google DeepMind", "HEADQUARTERED_IN", "London"),
]
