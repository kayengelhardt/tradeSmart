# TradeSmart PowerX Scanner - Quick Launch Guide

## 🚀 How to Launch Each GUI

You now have **4 different GUI versions** to compare!

---

## 1️⃣ Streamlit (Web-based - EASIEST)

```bash
streamlit run ts_streamlit_gui.py
```

**What to expect:**
- Opens in your web browser automatically
- Beautiful, modern interface with tabs
- Colorful metrics and charts
- URL: http://localhost:8501

**Best for:** Data visualization, modern look, ease of use

---

## 2️⃣ Gradio (Web-based - SIMPLEST)

```bash
python3 ts_gradio_gui.py
```

**What to expect:**
- Opens in your web browser automatically
- Clean, minimal interface
- Simple tabs and forms
- URL: http://localhost:7860

**Best for:** Quick prototypes, sharing demos

---

## 3️⃣ PyQt6 (Desktop - MOST POWERFUL)

```bash
python3 ts_pyqt_gui.py
```

**What to expect:**
- Native desktop window
- Professional look with menu bar
- Progress bars and threading
- Fastest performance

**Best for:** Professional desktop applications

---

## 4️⃣ wxPython (Desktop - NATIVE FEEL)

```bash
python3 ts_powerx_gui.py
```

**What to expect:**
- Native desktop window
- Mac/Windows/Linux native appearance
- Traditional desktop app feel
- Already running!

**Best for:** Cross-platform native apps

---

## 🎯 Recommended Testing Order

1. **Start with Streamlit** - Most impressive visual experience
2. **Try Gradio** - See how simple it can be
3. **Launch PyQt6** - Experience desktop power
4. **Compare with wxPython** - Already running!

---

## ⚡ Quick Test

For any GUI, try this:

1. **Single Stock Tab:**
   - Enter: `AAPL`
   - Direction: `Both`
   - Click Analyze
   - Wait ~45 seconds

2. **Multi-Stock Scanner Tab:**
   - Enter: `AAPL,MSFT,TSLA`
   - Direction: `Long`
   - Click Scan
   - Wait ~2-3 minutes

---

## 📊 Visual Comparison

| GUI | Type | Look | Speed | Ease |
|-----|------|------|-------|------|
| **Streamlit** | Web | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Gradio** | Web | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **PyQt6** | Desktop | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **wxPython** | Desktop | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |

---

## 💡 Tips

- **Web GUIs (Streamlit/Gradio):** Can be shared online easily
- **Desktop GUIs (PyQt6/wxPython):** Can be packaged as executables
- **All versions** use the same PowerX strategy backend
- **All versions** have the same features and functionality
- **API limits** apply to all: 25 requests/day on free tier

---

## 🛑 To Stop Web Apps

- Press `Ctrl+C` in the terminal running the app

## 🛑 To Stop Desktop Apps

- Close the window or use the File → Exit menu

---

Enjoy exploring the different GUI frameworks! 🎉
