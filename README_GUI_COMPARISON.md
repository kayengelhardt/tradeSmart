# TradeSmart PowerX Scanner - GUI Comparison

This project includes **4 different GUI implementations** of the same PowerX trading strategy scanner, allowing you to compare different Python GUI frameworks.

## Available GUI Versions

### 1. **wxPython** (Desktop - Native)
**File:** `ts_powerx_gui.py`

**Pros:**
- Native look and feel on each platform (Mac, Windows, Linux)
- Comprehensive widget set
- Professional appearance
- Good documentation

**Cons:**
- Larger installation size
- Steeper learning curve
- More verbose code

**Launch:**
```bash
python3 ts_powerx_gui.py
```

---

### 2. **Streamlit** (Web - Modern)
**File:** `ts_streamlit_gui.py`

**Pros:**
- Beautiful, modern UI out of the box
- Very easy to create data apps
- Auto-reload during development
- Great for data visualization
- Minimal code required

**Cons:**
- Web-based (runs in browser)
- Less control over layout
- Requires server to run

**Launch:**
```bash
streamlit run ts_streamlit_gui.py
```

Opens in browser at: http://localhost:8501

---

### 3. **Gradio** (Web - Simple)
**File:** `ts_gradio_gui.py`

**Pros:**
- Extremely simple to build
- Clean, minimal interface
- Easy to share (can create public links)
- Great for ML/AI demos
- Very quick prototyping

**Cons:**
- Web-based (runs in browser)
- Less customization than desktop apps
- Limited layout control

**Launch:**
```bash
python3 ts_gradio_gui.py
```

Opens in browser at: http://localhost:7860

---

### 4. **PyQt6** (Desktop - Professional)
**File:** `ts_pyqt_gui.py`

**Pros:**
- Most powerful and feature-rich
- Professional-grade applications
- Full control over UI
- Cross-platform
- Native performance
- Multi-threading support

**Cons:**
- Steeper learning curve
- More complex code
- Licensing considerations (GPL or commercial)

**Launch:**
```bash
python3 ts_pyqt_gui.py
```

---

## Installation

### Install all dependencies:
```bash
pip install -r requirements.txt
```

### Or install individually:

**For wxPython:**
```bash
pip install wxPython
```

**For Streamlit:**
```bash
pip install streamlit
```

**For Gradio:**
```bash
pip install gradio
```

**For PyQt6:**
```bash
pip install PyQt6
```

---

## Feature Comparison

| Feature | wxPython | Streamlit | Gradio | PyQt6 |
|---------|----------|-----------|--------|-------|
| **Type** | Desktop | Web | Web | Desktop |
| **Ease of Use** | Medium | Very Easy | Very Easy | Hard |
| **Look & Feel** | Native | Modern | Clean | Professional |
| **Customization** | High | Medium | Low | Very High |
| **Performance** | Excellent | Good | Good | Excellent |
| **Threading** | Manual | Automatic | Automatic | Manual |
| **Distribution** | Executable | Server | Server | Executable |
| **Learning Curve** | Moderate | Low | Very Low | Steep |
| **Best For** | Desktop apps | Data dashboards | Quick demos | Enterprise apps |

---

## Quick Start Guide

### 1. Activate your virtual environment:
```bash
source bin/activate
```

### 2. Choose a GUI and launch:

**Try Streamlit (Recommended for beginners):**
```bash
streamlit run ts_streamlit_gui.py
```

**Try Gradio (Simplest):**
```bash
python3 ts_gradio_gui.py
```

**Try PyQt6 (Most powerful):**
```bash
python3 ts_pyqt_gui.py
```

**Try wxPython (Native feel):**
```bash
python3 ts_powerx_gui.py
```

---

## All Versions Include:

✅ Single stock analysis
✅ Multi-stock scanner
✅ Real-time PowerX signal detection
✅ RSI, MACD, and SMA calculations
✅ Long and short signal analysis
✅ API rate limiting (free tier friendly)
✅ Help and documentation
✅ Settings for API key

---

## Recommendations

**For beginners:** Start with **Streamlit** - it's the easiest and looks great

**For quick prototypes:** Use **Gradio** - minimal code, fast results

**For professional desktop apps:** Use **PyQt6** - most powerful, best control

**For native desktop feel:** Use **wxPython** - looks native on each platform

---

## Notes

- All versions use the same underlying `ts.py` PowerX strategy module
- Free Alpha Vantage API key is included (25 requests/day limit)
- 12-second delay between API calls to respect rate limits
- Analysis takes ~45 seconds per stock (4 API calls needed)
- Multi-stock scanning can take several minutes

---

## Testing Tips

1. **Single Stock Test:** Try analyzing "AAPL" first to verify everything works
2. **Compare UI:** Launch multiple versions side-by-side to compare
3. **Performance:** Desktop apps (wxPython, PyQt6) feel more responsive
4. **Web Apps:** Streamlit and Gradio are easier to share with others

Enjoy comparing the different GUI frameworks!
