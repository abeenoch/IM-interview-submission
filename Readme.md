# Product Data Extraction Pipeline - Documentation

## Overview

This project implements an end-to-end data extraction pipeline that processes supermarket leaflet images, extracts product details using AI vision models, and displays the results in a web application.

---

## Step-by-Step Process

### Step 1: Understanding the Problem

**Challenge**: Extract structured product data (name, price, variants, etc.) from complex supermarket leaflet images.

**Analysis of Approaches**:

| Approach | Pros | Cons |
|----------|------|------|
| **Pure OCR** | Captures all visible text | No context - outputs jumbled text like "RICE CAKE $1.99 EVERY DAY..." |
| **Vision Model + OCR** | Understands context, outputs structured data | Requires API access |

**Decision**: Use a **multimodal vision model** (Google Gemini) that combines visual understanding with text extraction. This approach:
1. Identifies product regions spatially
2. Associates prices with their corresponding products
3. Extracts structured JSON data directly

---

### Step 2: Choosing the Technology

**Why Google Gemini Vision API?**

1. **Multimodal Understanding**: Gemini processes images and text together, understanding relationships between visual elements
2. **Structured Output**: Can be prompted to return JSON with specific schema
3. **Cost Efficient**: 15 requests/minute, 1M tokens/minute.
4. **Easy Integration**: Python SDK with simple API



---

### Step 3: Architecture


**Data Flow**:
```
[Leaflet Images] → [extractor.py] → [Gemini API] → [data.json] → [app.py] → [Frontend]
```

---

### Step 4: Implementing the Extractor (extractor.py)

**Design Decisions**:

1. **Structured Prompt Engineering**: The prompt explicitly defines the JSON schema expected:
```python
prompt = """Analyze this supermarket leaflet image and extract ALL product information...
Return as JSON array:
[{"product_name": "...", "price": 1.99, ...}]
"""
```

2. **Response Parsing**: Handle Gemini's markdown-wrapped JSON responses:
```python
# Clean markdown code blocks
if text.startswith("```json"):
    text = text[7:]
```

3. **Batch Processing**: Process all images in a folder and assign unique IDs(instruction says to process attached images-2):
```python
for image_file in image_files:
    products = extract_products_from_image(str(image_file))
    for product in products:
        product['id'] = product_id
        product_id += 1
```
4. **Post validation check**: Implement check to be sure that final results all contain all the required fields, beacuse Gmeini model does semantic interpretation not strict counting, also tightened the prompt to extract only products that have a numeric price, unit price and price label.

5. **Strict llm prompting**: tightened the prompt to extract only products that have a numeric price, unit price and price label.

---

### Step 5: Building the Backend (app.py), would uuse FASTAPI in production setting.

**Flask Routes**:

| Route | Method | Purpose |
|-------|--------|---------|
| `/` | GET | Serve frontend HTML |
| `/api/products` | GET | Return extracted products |
| `/api/extract` | POST | Trigger extraction pipeline |
| `/api/product/<id>` | GET | Get single product |

**Why Flask?**
- Lightweight.

---

### Step 6: Creating the Frontend (index.html)

**Requirements Met**:

1. **Displays extracted data in tabular form**
   - Responsive table with all product fields
   - Stats card showing total extracted product count

2. **Clickable rows simulating item selection**
   - Row click triggers modal with full product details
   - Visual indication of selected row



---

## How to Run

### Prerequisites
- Python 3.8+
- Google API Key (get free at https://aistudio.google.com/apikey)

### Setup

1. **Install dependencies**:
```bash
cd IM
pip install -r requirements.txt
```

2. **Configure API key**:
```bash
# Create .env file
echo "GOOGLE_API_KEY=your_key_here" > .env
```

3. **Add leaflet images**:
```bash
# Create images folder and add your leaflet images
mkdir images
# Copy your .jpg/.png leaflet files into images/
```

4. **Run the application**:
```bash
python app.py
```

5. **Open browser**:
```
http://localhost:5000
```

---

## Extraction Schema

Each product is extracted with the following structure:

```json
{
  "id": 1,
  "product_name": "Hillcrest Rice Cake Bars 5pk/90g",
  "brand": "Hillcrest",
  "price": 1.99,
  "price_label": "every day",
  "unit_price": "$2.21 per 100g",
  "variants": ["Chocolate", "Strawberry"],
  "category": "snacks",
  "description": null,
  "image_source": "leaflet1.png"
}
```

---

## Why This Approach Works

### Vision Model Advantage

**Pure OCR Output**:
```
Hillcrest RICE CAKE BARS $1.99 every day Chocolate or Strawberry 
$2.21 per 100g NEW RECIPE BANANA BREAD $4.49...
```

**Vision Model Output** :
```json
[
  {
    "product_name": "Hillcrest Rice Cake Bars 5pk/90g",
    "price": 1.99,
    "variants": ["Chocolate", "Strawberry"]
  },
  {
    "product_name": "Banana Bread 5pk/500g",
    "price": 4.49
  }
]
```

The vision model understands:
- Spatial relationships (which price goes with which product)
- Visual context (sale badges, promotional labels)
- Product groupings (variants of the same item)

---



---

## Potential Improvements

Given more time, these enhancements could be added:

1. **Image Upload**: Allow uploading images via the web interface
2. **Product Editing**: Edit extracted data before saving
3. **Export Options**: CSV/Excel export

---


