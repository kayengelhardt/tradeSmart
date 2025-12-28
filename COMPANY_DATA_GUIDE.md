# Company Data & Rating System Guide

## 🎉 New Feature Added!

A comprehensive company fundamental data analysis and rating system has been added to TradeSmart!

---

## 📊 What's New

### **Company Data Tab**
A new tab has been added to the Streamlit GUI that provides:

1. **Fundamental Data Fetching**
   - Company Overview (sector, industry, market cap, P/E, etc.)
   - Income Statement (annual and quarterly)
   - Balance Sheet (annual and quarterly)
   - Cash Flow Statement (annual and quarterly)
   - Earnings History
   - Dividend History

2. **Automated Rating System**
   - P/E Ratio analysis (vs. threshold and 6-year average)
   - Dividend history rating (10-year growth analysis)
   - Equity ratio rating (financial health)
   - 10-year performance rating
   - Maximum drawdown rating
   - Earnings growth rating
   - **Total Score**: 0-7 points with percentage

3. **Local Data Caching**
   - All data saved locally in `data/SYMBOL/` directory
   - Each data type stored as JSON
   - Cache validity: 30 days (configurable)
   - Saves API costs and speeds up repeat queries

4. **Force Reload Option**
   - Checkbox to force refresh from Alpha Vantage
   - Updates outdated cached data
   - Useful when you need latest quarterly reports

---

## 🚀 How to Use

### **Access the Company Data Tab**

1. Open Streamlit GUI: `http://localhost:8501`
2. Click on the **"🏢 Company Data"** tab
3. Enter a stock symbol (e.g., AAPL, MSFT, GOOGL)
4. (Optional) Check "Force Reload" to refresh data
5. Click **"🔄 Load & Analyze"**

### **What You'll See**

1. **Cache Status** (expandable)
   - Shows which data is cached and how old it is
   - ✅ Fresh (< 30 days)
   - ⚠️ Outdated (> 30 days)
   - ❌ Not Cached

2. **Rating Summary**
   - Total Score (out of 7.0)
   - Percentage score
   - Rating interpretation (Excellent/Good/Fair/Poor)

3. **Detailed Rating Table**
   - All metrics with values and scoring details
   - Explanations for each rating decision

4. **Score Breakdown**
   - Individual category scores
   - Visual indicators (✅/○/❌)

5. **Raw Company Data** (expandable sections)
   - Company Overview
   - Income Statement
   - Balance Sheet
   - Cash Flow
   - Earnings
   - Dividends

---

## 📁 Data Storage Structure

```
data/
└── AAPL/
    ├── overview.json
    ├── income_statement.json
    ├── balance_sheet.json
    ├── cash_flow.json
    ├── earnings.json
    └── dividends.json
```

Each JSON file contains:
- The raw data from Alpha Vantage
- Metadata: `_cached_at`, `_symbol`, `_function`

---

## 🎯 Rating Schema

Based on your `rating schema.md`, the system evaluates:

### **1. P/E Ratio I** (1 point)
- ✅ 1 point: P/E < 30
- ❌ KO: P/E > 30

### **2. P/E Ratio II** (1 point)
- ✅ 1 point: Current P/E < 6-year average
- ○ 0.5 points: Current P/E slightly above (≤2 points)
- ❌ 0 points: Current P/E well above average
- *Note: Requires historical P/E data*

### **3. Dividend History** (1 point)
- ✅ 1 point: Increased over 10 years, no cuts
- ○ 0.5 points: Increased but with cuts
- ❌ 0 points: Decreased
- ❌ KO: Went to 0

### **4. Equity Ratio** (1 point)
- ✅ 1 point: > 45%
- ○ 0.5 points: 25% - 45%
- ❌ 0 points: < 25%

### **5. Max Drawdown** (1 point)
- ✅ 1 point: < 35%
- ○ 0.5 points: < 50%
- ❌ KO: > 60%
- *Note: Requires 10-year price history*

### **6. 10-Year Performance** (1 point)
- ✅ 1 point: > 100%
- ○ 0.5 points: 50% - 100%
- ❌ 0 points: < 50%
- ❌ KO: < 0%
- *Note: Requires 10-year price history*

### **7. Earnings Growth** (1 point)
- ✅ 1 point: Next year EPS > current year
- ○ 0 points: Next year EPS > 0 but declining
- ❌ KO: Negative growth
- *Note: Requires EPS estimates*

---

## ⚠️ Current Limitations

Some metrics require data not directly available from Alpha Vantage free tier:

1. **6-Year Average P/E**: Requires historical P/E data
2. **10-Year Price Performance**: Requires historical price data
3. **Maximum Drawdown**: Requires historical price data
4. **Future EPS Estimates**: Requires analyst estimates
5. **10-Year Dividend History**: Partially available

These are marked as "N/A" in the rating table with explanations.

---

## 💡 Tips

### **Save API Costs**
- Data is cached for 30 days automatically
- Only use "Force Reload" when you need fresh data
- Check cache status before loading

### **Best Practices**
- Run company analysis quarterly (when new reports come out)
- Compare multiple companies in the same sector
- Review the detailed rating table to understand scoring
- Check raw data for additional insights

### **Understanding Ratings**
- **80-100%**: 🌟 Excellent - Strong fundamental company
- **60-79%**: ✓ Good - Solid fundamentals
- **40-59%**: ○ Fair - Mixed signals
- **0-39%**: ⚠ Poor - Weak fundamentals

---

## 🔧 Technical Details

### **Modules Created**

1. **`company_data.py`**
   - `CompanyDataManager` class
   - Handles API calls, caching, and data storage
   - Methods for each data type (overview, income, balance, etc.)

2. **`company_rating.py`**
   - `CompanyRating` class
   - Calculates all rating metrics
   - Generates rating tables and summaries

3. **Updated `ts_streamlit_gui.py`**
   - New Company Data tab
   - Integration with company data and rating modules

### **Dependencies**
- `requests`: For API calls
- `pandas`: For data manipulation
- `streamlit`: For GUI

---

## 📈 Example Usage

### **Command Line Test**

Test the company data module:
```bash
python3 company_data.py
```

Test the rating system:
```bash
python3 company_rating.py
```

### **In Streamlit**

1. Navigate to Company Data tab
2. Enter "AAPL"
3. Click "Load & Analyze"
4. Wait ~2 minutes (if fetching from API)
5. Review the comprehensive analysis!

---

## 🎓 Future Enhancements

Possible improvements:
1. Add historical price data for drawdown/performance calculations
2. Integrate earnings estimates from other sources
3. Add peer comparison features
4. Export rating tables to Excel/PDF
5. Add charts for financial trends
6. Implement multi-company batch rating

---

## 📚 Resources

- [Alpha Vantage Fundamental Data API](https://www.alphavantage.co/documentation/#fundamentals)
- [Rating Schema](./rating%20schema.md)
- [Company Data Module](./company_data.py)
- [Company Rating Module](./company_rating.py)

---

**Enjoy the new company analysis features!** 🚀
