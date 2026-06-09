import gradio as gr
from generate import ask


def handle_query(question):
    if not question.strip():
        return "Please enter a question.", ""
    result = ask(question)
    sources_text = "\n".join(f"• {s}" for s in result["sources"])
    return result["answer"], sources_text


with gr.Blocks(title="SCSU Unofficial Guide") as demo:
    gr.Markdown(
        """
        # 🎓 SCSU Unofficial Guide
        ### Student-powered knowledge about Saint Cloud State University
        Ask anything about professors, courses, or campus life — answers come from real student reviews.
        """
    )

    with gr.Row():
        with gr.Column():
            question_input = gr.Textbox(
                label="Your Question",
                placeholder='e.g. "What do students say about Matt Julius?" or "Is Business Law difficult?"',
                lines=2
            )
            ask_button = gr.Button("Ask", variant="primary")

        with gr.Column():
            answer_output = gr.Textbox(label="Answer", lines=10, interactive=False)
            sources_output = gr.Textbox(label="Sources (documents used)", lines=4, interactive=False)

    gr.Markdown(
        """
        ---
        **Example questions:**
        - What do students say about Matt Julius?
        - Which professors at SCSU give good feedback?
        - What is it like taking math at SCSU?
        - What do students think about John Harvey's history classes?
        """
    )

    ask_button.click(fn=handle_query, inputs=question_input, outputs=[answer_output, sources_output])
    question_input.submit(fn=handle_query, inputs=question_input, outputs=[answer_output, sources_output])


if __name__ == "__main__":
    demo.launch()
