# 📝 Translation-Validator

**Translation-Validator** is a web-based application designed to review and validate translated text using a Large Language Model (LLM).  
The system focuses on **explaining how a given translation differs from the source text**, helping human reviewers make informed decisions.

---

## 🚀 Features

- 📤 Upload CSV files containing source text and translations  
- 🔄 Navigate translations row by row (Next / Previous)  
- 🤖 AI-powered explanation of translation differences  
- ✅ Manual review: Accept or Reject translations  
- 📥 Download final reviewed report as CSV  
- 👤 User profile with uploaded CSV history  

---

## 🧠 LLM Used

- **Qwen/Qwen2.5-1.5B-Instruct**
  - Instruction-tuned LLM
  - Used **only for explanation**
  - No automatic verdict or scoring
  - Works on CPU or GPU

---

## 🏗️ Tech Stack

### Backend
- FastAPI  
- SQLite  
- Hugging Face Transformers  
- PyTorch  

### Frontend
- HTML  
- CSS  
- JavaScript 

---

## 📄 CSV Format

The uploaded CSV file should contain at least the following columns:

| Column Name       | Description               |
|------------------|---------------------------|
| sno              | Serial number             |
| sourcetext       | Original source sentence  |
| giventranslation | User-provided translation |

Optional metadata columns such as `type`, `domain`, and `language` are also supported.

---

## ⚙️ Installation

```bash
git clone  https://github.com/VKaaviya/Translation-Validator
cd Translation-Validator
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
