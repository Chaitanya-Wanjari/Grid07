def build_thread_context(parent_post, comment_history, human_reply):
    context = f"""
[ORIGINAL POST]
{parent_post}

[THREAD HISTORY]
{" | ".join(comment_history)}

[CURRENT HUMAN REPLY]
{human_reply}
"""
    return context.strip()