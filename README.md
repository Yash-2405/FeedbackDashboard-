# 📊 SentimentScope-3D-Customer-Feedback-Insights

An **interactive web application** to analyze customer feedback, detect sentiment, and visualize insights in a **beautiful 3D animated dashboard**.  
Built with **FastAPI (Python)** for the backend and **Chart.js + HTML/CSS** for the frontend.

---

## 🎥 Demo Video
Watch the full demo of the project here:  
[Demo Video](https://drive.google.com/file/d/1fayDGxiaQYN6kDSiyk0gU_TeV9ss0krz/view?usp=sharing) 

---

## ✨ Features
- 📤 **Upload CSV** containing customer feedback  
- 📊 **Automatic sentiment analysis** (Positive / Negative / Neutral) using `TextBlob`  
- 📈 **Interactive dashboard** with:
  - Sentiment trend over time
  - Sentiment by region
  - Sentiment by age group
  - Top positive and negative keywords
- 🎨 **3D animated UI** with hover tilt effects  
- 📥 **Export Processed CSV** with sentiment labels  
- 🖱 **Drag & Drop file upload** + file validation

---

## 🛠️ Tech Stack
**Frontend:**
- HTML, CSS, JavaScript
- Chart.js (visualizations)

**Backend:**
- Python 3
- FastAPI
- Pandas
- TextBlob

---
## 🚀 Installation & Setup

### 1️⃣ Clone the repository
```bash
git clone https://github.com/Yash-2405/SentimentScope-3D-Customer-Feedback-Insights.git
cd SentimentScope-3D-Customer-Feedback-Insights
```
### 2️⃣ Create virtual environment
```bash
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
```
### 3️⃣ Install dependencies
```bash
pip install -r requirements.txt
```
### 4️⃣ Run the app
```bash
uvicorn app.main:app --reload
```

### 5️⃣ Open in browser
```bash
http://127.0.0.1:8000
```
---

## 📄 CSV File Format
The CSV should contain at least one text column with feedback, such as:
```bash
feedback,rating,date,region,age_group
I love this product!,5,2024-08-01,North America,25-34
Worst service ever.,1,2024-08-03,Europe,35-44
It's okay, nothing special.,3,2024-08-04,Asia,18-24
```
---

## 📷 Screenshots

## Upload Page
<img width="1881" height="829" alt="Screenshot 2025-08-12 112515" src="https://github.com/user-attachments/assets/0afa88e4-a026-4b41-9c37-4b2462264c6e" />

## DashBoard Page
<img width="1734" height="873" alt="Screenshot 2025-08-12 112631" src="https://github.com/user-attachments/assets/4d7a718a-ac3a-407f-afc6-b57c7a723f14" />

---

## 📜 License
This project is licensed under the MIT License.

---
## 🙌 Acknowledgements

FastAPI

Chart.js

TextBlob

---

## 🔗 Connect

Author: YASH V

[LinkedIn](https://www.linkedin.com/in/yash-v-/)

[GitHub](https://github.com/Yash-2405)
