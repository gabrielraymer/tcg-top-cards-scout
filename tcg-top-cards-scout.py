# pip install requests
import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import webbrowser
from datetime import datetime
import threading

class TCGTopCardsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("TCG Top Cards Scout")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        self.game_var = tk.StringVar(value="Magic: The Gathering")
        self.selected_sets = []
        self.product_var = tk.StringVar(value="Booster")

        self.create_widgets()
        self.cache_sets = {}  # game -> list of {'name':, 'code':}

    def create_widgets(self):
        frame = ttk.Frame(self.root, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)

        # Game selection
        ttk.Label(frame, text="Game:").grid(row=0, column=0, sticky="w")
        game_combo = ttk.Combobox(frame, textvariable=self.game_var,
                                  values=["Magic: The Gathering", "Pokémon TCG"],
                                  state="readonly")
        game_combo.grid(row=0, column=1, sticky="ew", pady=5)
        game_combo.bind("<<ComboboxSelected>>", self.on_game_change)

        # Search sets
        ttk.Label(frame, text="Search sets:").grid(row=1, column=0, sticky="w")
        self.search_entry = ttk.Entry(frame)
        self.search_entry.grid(row=1, column=1, sticky="ew", pady=5)
        self.search_entry.bind("<KeyRelease>", self.filter_sets)

        self.set_listbox = tk.Listbox(frame, selectmode=tk.MULTIPLE, height=8)
        self.set_listbox.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=5)

        add_btn = ttk.Button(frame, text="Add Selected →", command=self.add_selected)
        add_btn.grid(row=3, column=0, sticky="w")

        self.selected_listbox = tk.Listbox(frame, height=6)
        self.selected_listbox.grid(row=4, column=0, columnspan=2, sticky="nsew", pady=5)

        remove_btn = ttk.Button(frame, text="Remove Selected", command=self.remove_selected)
        remove_btn.grid(row=5, column=0, sticky="w")

        # Product
        ttk.Label(frame, text="Sealed Product:").grid(row=6, column=0, sticky="w")
        self.product_combo = ttk.Combobox(frame, textvariable=self.product_var, state="readonly")
        self.product_combo.grid(row=6, column=1, sticky="ew", pady=5)

        # Fetch button
        fetch_btn = ttk.Button(frame, text="Fetch Top 10", command=self.start_fetch)
        fetch_btn.grid(row=7, column=0, columnspan=2, pady=10)

        self.status = ttk.Label(frame, text="Ready", relief="sunken", anchor="w")
        self.status.grid(row=8, column=0, columnspan=2, sticky="ew")

        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(2, weight=1)
        frame.rowconfigure(4, weight=1)

        self.on_game_change(None)  # init

    def on_game_change(self, event):
        game = self.game_var.get()
        products = {
            "Magic: The Gathering": ["Draft Booster", "Set Booster", "Collector Booster", "Booster Box", "Bundle", "Commander Deck"],
            "Pokémon TCG": ["Booster Pack", "Elite Trainer Box", "Booster Box", "Ultra Premium Collection", "Theme Deck"]
        }
        self.product_combo['values'] = products.get(game, [])
        self.product_var.set(products.get(game, [""])[0])

        self.load_sets(game)
        self.filter_sets(None)

    def load_sets(self, game):
        if game in self.cache_sets:
            return

        self.status.config(text="Loading sets...")
        self.root.update()

        if game == "Magic: The Gathering":
            url = "https://api.scryfall.com/sets"
            try:
                r = requests.get(url, timeout=10)
                r.raise_for_status()
                data = r.json()
                sets = [{"name": s["name"], "code": s["code"]} for s in data["data"] if s.get("card_count", 0) > 0]
                sets.sort(key=lambda x: x["name"])
                self.cache_sets[game] = sets
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load MTG sets: {e}")
                self.cache_sets[game] = []
        else:  # Pokémon
            url = "https://api.pokemontcg.io/v2/sets"
            try:
                r = requests.get(url, timeout=10)
                r.raise_for_status()
                data = r.json()
                sets = [{"name": s["name"], "code": s["id"]} for s in data["data"]]
                sets.sort(key=lambda x: x["name"])
                self.cache_sets[game] = sets
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load Pokémon sets: {e}")
                self.cache_sets[game] = []

        self.status.config(text="Ready")

    def filter_sets(self, event):
        game = self.game_var.get()
        if game not in self.cache_sets:
            return

        query = self.search_entry.get().lower().strip()
        self.set_listbox.delete(0, tk.END)

        for s in self.cache_sets[game]:
            if not query or query in s["name"].lower():
                self.set_listbox.insert(tk.END, s["name"])

    def add_selected(self):
        sel = self.set_listbox.curselection()
        game = self.game_var.get()
        if not sel or game not in self.cache_sets:
            return

        for i in sel:
            name = self.set_listbox.get(i)
            code = next((s["code"] for s in self.cache_sets[game] if s["name"] == name), None)
            if code and (name, code) not in self.selected_sets:
                self.selected_sets.append((name, code))
                self.selected_listbox.insert(tk.END, name)

    def remove_selected(self):
        sel = self.selected_listbox.curselection()
        for i in reversed(sel):
            del self.selected_sets[i]
            self.selected_listbox.delete(i)

    def start_fetch(self):
        if not self.selected_sets:
            messagebox.showinfo("Info", "Select at least one set first.")
            return

        threading.Thread(target=self.fetch_top_cards, daemon=True).start()

    def fetch_top_cards(self):
        self.status.config(text="Fetching cards... (this may take a minute)")
        self.root.update()

        game = self.game_var.get()
        product = self.product_var.get()
        results = {}

        try:
            for set_name, set_code in self.selected_sets:
                cards = self.fetch_set_cards(game, set_code)
                priced = self.get_priced_cards(game, cards)
                top10 = sorted(priced, key=lambda x: x["price"], reverse=True)[:10]
                results[set_name] = top10

            html = self.generate_html(results, game, product)
            with open("tcg_top_cards.html", "w", encoding="utf-8") as f:
                f.write(html)

            webbrowser.open("tcg_top_cards.html")
            self.status.config(text="Done! HTML file opened.")

        except Exception as e:
            self.status.config(text=f"Error: {str(e)}")
            messagebox.showerror("Fetch Error", str(e))

    def fetch_set_cards(self, game, set_code):
        cards = []
        if game == "Magic: The Gathering":
            url = f"https://api.scryfall.com/cards/search?q=set:{set_code}&unique=prints&order=set"
            while url:
                r = requests.get(url, timeout=15)
                r.raise_for_status()
                data = r.json()
                cards.extend(data["data"])
                url = data.get("next_page")
        else:  # Pokémon
            page = 1
            while True:
                url = f"https://api.pokemontcg.io/v2/cards?q=set.id:{set_code}&page={page}&pageSize=250"
                r = requests.get(url, timeout=15)
                r.raise_for_status()
                data = r.json()
                cards.extend(data["data"])
                if len(data["data"]) < 250:
                    break
                page += 1
        return cards

    def get_priced_cards(self, game, cards):
        priced = []
        for card in cards:
            if game == "Magic: The Gathering":
                prices = card.get("prices", {})
                usd = float(prices.get("usd") or 0)
                usd_f = float(prices.get("usd_foil") or 0)
                price = max(usd, usd_f)
                variant = "Foil" if usd_f > usd else "Non-foil"
                img = card.get("image_uris", {}).get("normal") or card.get("image_uris", {}).get("small")
            else:  # Pokémon
                tcg = card.get("tcgplayer", {}).get("prices", {})
                price = 0
                variant = "Normal"
                for k, v in tcg.items():
                    m = v.get("market") or 0
                    if m > price:
                        price = m
                        variant = k.capitalize()
                img = card.get("images", {}).get("large") or card.get("images", {}).get("small")

            if price > 0 and img:
                priced.append({
                    "name": card.get("name", "Unknown"),
                    "price": price,
                    "variant": variant,
                    "image": img
                })
        return priced

    def generate_html(self, results, game, product):
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>TCG Top Cards - {game}</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 20px; background:#f8f9fa; color:#333; }}
h1, h2 {{ text-align:center; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 20px; }}
.card {{ border:1px solid #ddd; border-radius:8px; overflow:hidden; background:white; text-align:center; padding:10px; }}
.card img {{ max-width:220px; height:auto; }}
.price {{ font-weight:bold; color:#006400; }}
</style>
</head>
<body>
<h1>Top 10 Valuable Cards • {game} • {now}</h1>
<p style="text-align:center;">Product: {product} • Data from Scryfall & Pokémon TCG API • Prices USD market approx.</p>
"""
        for set_name, top in results.items():
            html += f"<h2>Top 10 – {set_name}</h2>\n<div class='grid'>\n"
            for c in top:
                html += f"""<div class="card">
<img src="{c['image']}" alt="{c['name']}">
<p><strong>{c['name']}</strong></p>
<p class="price">${c['price']:.2f} ({c['variant']})</p>
</div>\n"""
            html += "</div><hr>\n"

        html += """<footer style="text-align:center; margin-top:40px; color:#666;">
Generated with TCG Top Cards Scout
</footer></body></html>"""
        return html


if __name__ == "__main__":
    root = tk.Tk()
    app = TCGTopCardsApp(root)
    root.mainloop()
