from flask import Flask, request, jsonify
import google.generativeai as genai
import fitz  # PyMuPDF

app = Flask(__name__)

# ✅ Gemini API Key
genai.configure(api_key="AIzaSyCbklp-4liOeh3M4dfeXA4ZajML52D_Zuw")

# ✅ Extract text from PDF
def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

# ✅ Load the document once
document_content = extract_text_from_pdf("Heart Disease.pdf")

# ✅ Initialize Gemini model
model = genai.GenerativeModel("gemini-1.5-flash")

# ✅ Serve simple HTML UI
@app.route("/", methods=["GET"])
def home():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>🩺 Medical Chatbot</title>
        <style>
            body { font-family: Arial; padding: 20px; background: #f4f4f4; }
            h2 { color: #1a73e8; }
            input, button { font-size: 16px; padding: 10px; }
            input { width: 80%; margin-right: 10px; }
            button { background: #1a73e8; color: white; border: none; cursor: pointer; }
            button:hover { background: #155ab6; }
            #response { margin-top: 20px; padding: 15px; background: #fff; border-left: 4px solid #1a73e8; }
        </style>
    </head>
    <body>
        <h2>Ask a Question About Heart Disease</h2>
        <input type="text" id="question" placeholder="Enter your question..." />
        <button onclick="ask()">Ask</button>
        <div id="response"></div>

        <script>
            async function ask() {
                const question = document.getElementById("question").value;
                const resDiv = document.getElementById("response");
                resDiv.innerHTML = "⏳ Thinking...";
                const res = await fetch("/chat", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ message: question })
                });
                const data = await res.json();
                resDiv.innerHTML = "<strong>Response:</strong><br>" + data.response;
            }
        </script>
    </body>
    </html>
    '''

# ✅ Chat API
@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("message", "").strip()

    if not user_input:
        return jsonify({"response": "⚠️ Please provide a valid question."}), 400

    prompt = f"""
Based on the document below, answer only if the answer is present in the content.
If not, reply: '❌ The answer is not in the document.'

--- Document Start ---
{document_content}
--- Document End ---

Question: {user_input}
Answer:
"""

    try:
        response = model.generate_content(prompt)
        reply = response.text.strip() if hasattr(response, "text") else str(response)
        return jsonify({"response": reply})
    except Exception as e:
        return jsonify({"response": f"❌ Error: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True)
