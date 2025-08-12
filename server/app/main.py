from fastapi import FastAPI, File, UploadFile, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from textblob import TextBlob
from collections import Counter
import io, json, re
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# NOTE: keep this if you run uvicorn from server/ directory
templates = Jinja2Templates(directory="app/templates")

# Global store for last processed DataFrame (simple in-memory store)
# This is per-process — fine for dev. For production use a DB / per-user storage.
LAST_DF = None
LAST_PAYLOAD = None  # store payload used for dashboard rendering

def clean_text(text):
    return re.sub(r"[^a-zA-Z\s]", "", str(text).lower())

def extract_keywords(feedbacks, n=8):
    words = []
    for text in feedbacks:
        words.extend(clean_text(text).split())
    stopwords = set(['the','and','is','was','for','with','a','an','to','in','of','it','this','that','but','be','are','on','my','i'])
    cleaned = [w for w in words if w not in stopwords and len(w) > 2]
    return [word for word, _ in Counter(cleaned).most_common(n)]

@app.get('/', response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse('index.html', {'request': request})

@app.post('/upload/', response_class=HTMLResponse)
async def upload_csv(request: Request, file: UploadFile = File(...)):
    global LAST_DF, LAST_PAYLOAD
    try:
        # Read uploaded CSV
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))

        # Find feedback/text column
        possible_text_cols = ['feedback','review','text','comment','message']
        text_col = None
        for c in possible_text_cols:
            if c in df.columns:
                text_col = c
                break
        if text_col is None:
            for c in df.columns:
                if df[c].dtype == object:
                    text_col = c
                    break
        if text_col is None:
            return HTMLResponse("<h3>No valid text column found in CSV</h3>", status_code=400)

        # compute sentiment
        df['sentiment_score'] = df[text_col].apply(lambda x: TextBlob(str(x)).sentiment.polarity)
        df['sentiment_label'] = df['sentiment_score'].apply(
            lambda x: 'Positive' if x > 0.05 else ('Negative' if x < -0.05 else 'Neutral')
        )

        # avg rating
        avg_rating = round(float(df['rating'].mean()), 2) if 'rating' in df.columns else None

        # trend
        trend_data = {}
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
            df = df.dropna(subset=['date'])
            trend = df.groupby([pd.Grouper(key='date', freq='D'), 'sentiment_label']).size().unstack(fill_value=0)
            trend_data = {str(k.date()): v.to_dict() for k, v in trend.iterrows()}

        # region summary
        region_summary = {}
        if 'region' in df.columns:
            for region, group in df.groupby('region'):
                region_summary[region] = group['sentiment_label'].value_counts().to_dict()

        # age group summary
        age_summary = {}
        if 'age_group' in df.columns:
            for ag, group in df.groupby('age_group'):
                age_summary[ag] = group['sentiment_label'].value_counts().to_dict()

        top_positive = extract_keywords(df[df['sentiment_label'] == 'Positive'][text_col].tolist(), n=8)
        top_negative = extract_keywords(df[df['sentiment_label'] == 'Negative'][text_col].tolist(), n=8)

        payload = {
            'rows': len(df),
            'avg_rating': avg_rating,
            'trend': trend_data,
            'region': region_summary,
            'age': age_summary,
            'top_positive': top_positive,
            'top_negative': top_negative
        }

        # store processed df & payload in memory for export endpoints
        LAST_DF = df.copy()
        LAST_PAYLOAD = payload

        return templates.TemplateResponse('dashboard_full.html', {'request': request, 'data_json': json.dumps(payload)})
    except Exception as e:
        return HTMLResponse(f"<h3>Error processing file: {str(e)}</h3>", status_code=500)


# ---------- Export endpoints using LAST_DF ----------
def ensure_last_df():
    if LAST_DF is None:
        raise HTTPException(status_code=404, detail="No processed data available. Upload a CSV first.")

@app.get("/export/csv")
def export_csv():
    """Return processed CSV (with sentiment columns)"""
    ensure_last_df()
    buf = io.StringIO()
    LAST_DF.to_csv(buf, index=False)
    buf.seek(0)
    return StreamingResponse(io.BytesIO(buf.getvalue().encode('utf-8')),
                             media_type="text/csv",
                             headers={"Content-Disposition": "attachment; filename=processed_feedback.csv"})

@app.get("/export/excel")
def export_excel():
    """Return processed Excel (.xlsx)"""
    ensure_last_df()
    output = io.BytesIO()
    # Use openpyxl engine (ensure openpyxl installed)
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        LAST_DF.to_excel(writer, index=False, sheet_name='ProcessedFeedback')
        writer.save()
    output.seek(0)
    return StreamingResponse(output,
                             media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                             headers={"Content-Disposition": "attachment; filename=processed_feedback.xlsx"})

@app.get("/export/pdf")
def export_pdf():
    """Return simple PDF report (top rows + summary)"""
    ensure_last_df()
    buffer = io.BytesIO()
    # Create a landscape report
    doc = SimpleDocTemplate(buffer, pagesize=landscape(letter), rightMargin=20, leftMargin=20, topMargin=20, bottomMargin=20)
    elements = []
    styles = getSampleStyleSheet()
    title = Paragraph("Customer Feedback Report", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))

    # Summary
    payload = LAST_PAYLOAD or {}
    summary_lines = []
    summary_lines.append(Paragraph(f"Rows processed: {payload.get('rows', '-')}", styles['Normal']))
    summary_lines.append(Paragraph(f"Average rating: {payload.get('avg_rating', '-')}", styles['Normal']))
    elements.extend(summary_lines)
    elements.append(Spacer(1, 12))

    # Add small table with top positive/negative keywords
    pos = payload.get('top_positive', [])
    neg = payload.get('top_negative', [])
    maxlen = max(len(pos), len(neg))
    table_data = [["Top Positive Keywords", "Top Negative Keywords"]]
    for i in range(maxlen):
        p = pos[i] if i < len(pos) else ""
        n = neg[i] if i < len(neg) else ""
        table_data.append([p, n])
    t = Table(table_data, colWidths=[260, 260])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f2f2f2")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold')
    ]))
    elements.append(t)
    elements.append(Spacer(1, 18))

    # Add first N rows of processed data as a small table (limit columns)
    display_cols = [c for c in LAST_DF.columns if c in ['date','region','age_group','product_category','rating','sentiment_label','feedback']]
    if len(display_cols) == 0:
        display_cols = LAST_DF.columns[:5].tolist()
    rows = [display_cols]
    for _, row in LAST_DF.head(20)[display_cols].iterrows():
        rows.append([str(row.get(c, ""))[:80] for c in display_cols])
    table2 = Table(rows, colWidths=[120]*len(display_cols))
    table2.setStyle(TableStyle([
        ('GRID',(0,0),(-1,-1),0.25,colors.grey),
        ('BACKGROUND',(0,0),(-1,0),colors.HexColor("#f7f7f7")),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold')
    ]))
    elements.append(table2)

    doc.build(elements)
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=feedback_report.pdf"})
