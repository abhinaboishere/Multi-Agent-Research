# from agents import build_reader_agent , build_search_agent , writer_chain , critic_chain

# def run_research_pipeline(topic : str) -> dict:

#     state = {}

#     #search agent working 
#     print("\n"+" ="*50)
#     print("step 1 - search agent is working ...")
#     print("="*50)

#     search_agent = build_search_agent()
#     search_result = search_agent.invoke({
#         "messages" : [("user", f"Find recent, reliable and detailed information about: {topic}")]
#     })
#     state["search_results"] = search_result['messages'][-1].content

#     print("\n search result ",state['search_results'])

#     #step 2 - reader agent 
#     print("\n"+" ="*50)
#     print("step 2 - Reader agent is scraping top resources ...")
#     print("="*50)

#     reader_agent = build_reader_agent()
#     reader_result = reader_agent.invoke({
#         "messages": [("user",
#             f"Based on the following search results about '{topic}', "
#             f"pick the most relevant URL and scrape it for deeper content.\n\n"
#             f"Search Results:\n{state['search_results'][:800]}"
#         )]
#     })

#     state['scraped_content'] = reader_result['messages'][-1].content

#     print("\nscraped content: \n", state['scraped_content'])

#     #step 3 - writer chain 

#     print("\n"+" ="*50)
#     print("step 3 - Writer is drafting the report ...")
#     print("="*50)

#     research_combined = (
#         f"SEARCH RESULTS : \n {state['search_results']} \n\n"
#         f"DETAILED SCRAPED CONTENT : \n {state['scraped_content']}"
#     )

#     state["report"] = writer_chain.invoke({
#         "topic" : topic,
#         "research" : research_combined
#     })

#     print("\n Final Report\n",state['report'])

#     #critic report 

#     print("\n"+" ="*50)
#     print("step 4 - critic is reviewing the report ")
#     print("="*50)

#     state["feedback"] = critic_chain.invoke({
#         "report":state['report']
#     })

#     print("\n critic report \n", state['feedback'])

#     return state



# if __name__ == "__main__":
#     topic = input("\n Enter a research topic : ")
#     run_research_pipeline(topic)

import re

from agents import build_reader_agent , build_search_agent , writer_chain , critic_chain


def extract_source_urls(text: str) -> list[str]:
    """Extract unique source URLs from text while preserving order.

    Cleans common trailing punctuation (periods, commas, parentheses, etc.)
    that often appears after URLs in running text.
    """
    url_pattern = r"https?://[^\s]+"
    raw_urls = re.findall(url_pattern, text)

    cleaned = []
    for u in raw_urls:
        u = re.sub(r"[\.,;:!?)\]\'}\"]+$", "", u)
        cleaned.append(u)

    return list(dict.fromkeys(cleaned))

def run_research_pipeline(topic : str) -> dict:

    state = {}

    #search agent working 
    print("\n"+" ="*50)
    print("step 1 - search agent is working ...")
    print("="*50)

    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages" : [("user", f"Find recent, reliable and detailed information about: {topic}")]
    })
    state["search_results"] = search_result['messages'][-1].content

    print("\n search result ",state['search_results'])

    #step 2 - reader agent 
    print("\n"+" ="*50)
    print("step 2 - Reader agent is scraping top resources ...")
    print("="*50)

    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages": [("user",
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results:\n{state['search_results'][:800]}"
        )]
    })

    state['scraped_content'] = reader_result['messages'][-1].content

    print("\nscraped content: \n", state['scraped_content'])

    #step 3 - writer chain 

    print("\n"+" ="*50)
    print("step 3 - Writer is drafting the report ...")
    print("="*50)

    research_combined = (
        f"SEARCH RESULTS : \n {state['search_results']} \n\n"
        f"DETAILED SCRAPED CONTENT : \n {state['scraped_content']}"
    )

    state["report"] = writer_chain.invoke({
        "topic" : topic,
        "research" : research_combined
    })

    # The writer model doesn't reliably follow the "list all URLs" instruction,
    # so guarantee real sources appear by extracting them ourselves with regex
    # (from the raw search results) and appending a Sources section if the
    # model didn't already include real links.
    source_urls = extract_source_urls(state["search_results"])
    report_already_has_sources = any(url in state["report"] for url in source_urls)

    if source_urls and not report_already_has_sources:
        sources_block = "\n\n## Sources\n" + "\n".join(f"- {url}" for url in source_urls)
        state["report"] = state["report"] + sources_block

    state["source_urls"] = source_urls

    print("\n Final Report\n",state['report'])

    #critic report 

    print("\n"+" ="*50)
    print("step 4 - critic is reviewing the report ")
    print("="*50)

    state["feedback"] = critic_chain.invoke({
        "report":state['report']
    })

    print("\n critic report \n", state['feedback'])

    return state



if __name__ == "__main__":
    topic = input("\n Enter a research topic : ")
    run_research_pipeline(topic)