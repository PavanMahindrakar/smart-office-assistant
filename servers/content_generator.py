# servers/content_generator.py
from langchain_community.llms import Ollama
from langchain_classic.prompts import PromptTemplate
from langchain_classic.chains import LLMChain


def generate_content(prompt_text: str):
    llm = Ollama(model="mistral")
    template = PromptTemplate(
        input_variables=["instruction"],
        template="Act as a professional office assistant. {instruction}\n\nWrite a clear, professional response."
    )
    chain = LLMChain(llm=llm, prompt=template)
    return chain.run({"instruction": prompt_text})
