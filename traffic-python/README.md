# Smart Traffic Signal Management System (Python version)

Python simulation of a four-way junction. The smart signal sets each lane's green time from its traffic density and is compared with a fixed 30 s timer on exactly the same traffic.

## Files

| File | Purpose |
|---|---|
| `traffic_signal.py` | Simulation core: vehicles, density, green time, waiting time |
| `compare.py` | Runs the 1-hour comparison, prints a table, saves `results.csv` and `comparison.png` |
| `draw.py` | Draws the junction with matplotlib |
| `app.py` | Streamlit web app (live junction and comparison) |
| `requirements.txt` | Python packages needed |

## How it works

1. Vehicles arrive in each lane at a random rate (40% bike, 50% car, 10% bus).
2. Weights: bike 0.5, car 1, bus 2.5. Lane density = sum of weights of waiting vehicles.
3. Green time = 10 s + (lane density / total density) x 60 s, at most 60 s. Fixed mode gives 30 s.
4. Lanes are served North, East, South, West, with 3 s of yellow between them.

## Run

```bash
pip install -r requirements.txt
python compare.py          # table + comparison.png
streamlit run app.py       # web app on http://localhost:8501
```

## Deploy (free) on Streamlit Community Cloud

1. Push these files to a public GitHub repository.
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click New app, choose the repository, branch `main` and main file `app.py`, then Deploy.

## Team

Muskan Shukla, Suhani Gupta, Shivangi Singh, Saina Umarvaishya. Computer Science & Engineering (Data Science), BBDITM.
