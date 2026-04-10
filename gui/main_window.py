"""
Fenêtre principale de l'application.

Regroupe la gestion des arrêts, des connexions, le calcul d'itinéraire,
la sauvegarde/chargement et la visualisation du graphe. Conception UX :
panneaux clairs, feedback immédiat, raccourcis et messages explicites.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from models import Network, Stop, Connection
from services import RouteService, StorageService, RouteResult, OptimizationCriteria

from .graph_canvas import GraphCanvas
from .styles import COLORS, FONTS, PAD, PAD_SM, PAD_LG


class MainWindow:
    """
    Interface graphique principale : modèle, logique et vue sont reliés
    ici ; la séparation modèle / services / gui reste respectée dans les modules.
    """

    def __init__(self) -> None:
        self._root = tk.Tk()
        self._root.title("Système de calcul d'itinéraire - Réseau de bus")
        self._root.minsize(900, 650)
        self._root.configure(bg=COLORS["bg_dark"])

        self._network = Network()
        self._route_service = RouteService(self._network)
        self._storage = StorageService()

        self._build_ui()
        self._root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self) -> None:
        """Construit la disposition : barre d'outils, panneau gauche, canvas droit."""
        # Barre supérieure (fichier + options)
        toolbar = tk.Frame(self._root, bg=COLORS["bg_panel"], height=44)
        toolbar.pack(fill=tk.X, side=tk.TOP, padx=0, pady=0)
        tk.Button(
            toolbar, text="📂 Charger", command=self._load_network,
            bg=COLORS["bg_button"], fg=COLORS["fg"], font=FONTS["body"],
            relief=tk.FLAT, padx=PAD_LG, pady=PAD_SM, cursor="hand2",
        ).pack(side=tk.LEFT, padx=PAD, pady=PAD)
        tk.Button(
            toolbar, text="💾 Sauvegarder", command=self._save_network,
            bg=COLORS["bg_button"], fg=COLORS["fg"], font=FONTS["body"],
            relief=tk.FLAT, padx=PAD_LG, pady=PAD_SM, cursor="hand2",
        ).pack(side=tk.LEFT, padx=PAD_SM, pady=PAD)
        self._show_distances_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            toolbar, text="Afficher distances/temps sur le graphe",
            variable=self._show_distances_var, command=self._toggle_show_distances,
            bg=COLORS["bg_panel"], fg=COLORS["fg"], selectcolor=COLORS["bg_input"],
            activebackground=COLORS["bg_panel"], activeforeground=COLORS["fg"],
            font=FONTS["small"],
        ).pack(side=tk.LEFT, padx=PAD_LG, pady=PAD)

        main = tk.PanedWindow(self._root, orient=tk.HORIZONTAL, bg=COLORS["bg_dark"], sashwidth=6)
        main.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        # Panneau gauche : formulaires
        left = tk.Frame(main, bg=COLORS["bg_panel"], width=320)
        main.add(left, minsize=280, width=320)

        # Notebook pour arrêts / connexions / itinéraire
        notebook = ttk.Style()
        notebook.theme_use("clam")
        notebook.configure("TNotebook", background=COLORS["bg_panel"])
        notebook.configure("TNotebook.Tab", padding=[PAD_LG, PAD], font=FONTS["section"])
        nb = ttk.Notebook(left)
        nb.pack(fill=tk.BOTH, expand=True, padx=PAD, pady=PAD)

        # --- Onglet Arrêts ---
        tab_stops = tk.Frame(nb, bg=COLORS["bg_panel"])
        nb.add(tab_stops, text="  Arrêts  ")
        self._build_stops_tab(tab_stops)

        # --- Onglet Connexions ---
        tab_conn = tk.Frame(nb, bg=COLORS["bg_panel"])
        nb.add(tab_conn, text="  Connexions  ")
        self._build_connections_tab(tab_conn)

        # --- Onglet Itinéraire ---
        tab_route = tk.Frame(nb, bg=COLORS["bg_panel"])
        nb.add(tab_route, text="  Itinéraire  ")
        self._build_route_tab(tab_route)

        # Canvas graphe à droite
        self._graph = GraphCanvas(main, width=500, height=500)
        main.add(self._graph, minsize=300)
        self._graph.set_network(self._network)
        self._graph.set_show_distances(self._show_distances_var.get())
        self._graph.on_stop_click(self._on_graph_stop_click)

        # Barre de statut (feedback UX)
        status_frame = tk.Frame(self._root, bg=COLORS["bg_panel"], height=28)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        self._status_label = tk.Label(status_frame, text="Prêt. Ajoutez des arrêts et des connexions.", bg=COLORS["bg_panel"], fg=COLORS["fg_dim"], font=FONTS["small"], anchor=tk.W)
        self._status_label.pack(fill=tk.X, padx=PAD_LG, pady=PAD_SM)

        self._selected_stop_for_route: str | None = None  # "start" or "end" or None
        self._start_stop_var: tk.StringVar = tk.StringVar()
        self._end_stop_var: tk.StringVar = tk.StringVar()

    def _make_label(
        self,
        parent: tk.Widget,
        text: str,
        *,
        bg: str | None = None,
        fg: str | None = None,
        font: tuple | None = None,
    ) -> tk.Label:
        return tk.Label(
            parent,
            text=text,
            bg=bg or COLORS["bg_panel"],
            fg=fg or COLORS["fg"],
            font=font or FONTS["body"],
        )

    def _make_entry(self, parent: tk.Widget, width: int = 20) -> tk.Entry:
        return tk.Entry(parent, width=width, bg=COLORS["bg_input"], fg=COLORS["fg"], insertbackground=COLORS["fg"], relief=tk.FLAT, font=FONTS["body"])

    def _build_stops_tab(self, parent: tk.Frame) -> None:
        tk.Label(parent, text="Ajouter un arrêt", bg=COLORS["bg_panel"], fg=COLORS["accent"], font=FONTS["section"]).pack(anchor=tk.W, pady=(0, PAD_SM))
        f_add = tk.Frame(parent, bg=COLORS["bg_panel"])
        f_add.pack(fill=tk.X, pady=PAD_SM)
        self._make_label(f_add, "Id:").pack(side=tk.LEFT, padx=(0, PAD_SM))
        self._entry_stop_id = self._make_entry(f_add, 10)
        self._entry_stop_id.pack(side=tk.LEFT, padx=PAD_SM)
        self._make_label(f_add, "Nom:").pack(side=tk.LEFT, padx=(PAD_LG, PAD_SM))
        self._entry_stop_name = self._make_entry(f_add, 14)
        self._entry_stop_name.pack(side=tk.LEFT, padx=PAD_SM)
        tk.Button(parent, text="Ajouter", command=self._add_stop, bg=COLORS["bg_button"], fg=COLORS["fg"], font=FONTS["body"], relief=tk.FLAT, padx=PAD, pady=PAD_SM, cursor="hand2").pack(anchor=tk.W, pady=PAD)

        tk.Label(parent, text="Modifier un arrêt", bg=COLORS["bg_panel"], fg=COLORS["accent"], font=FONTS["section"]).pack(anchor=tk.W, pady=(PAD_LG, PAD_SM))
        f_upd = tk.Frame(parent, bg=COLORS["bg_panel"])
        f_upd.pack(fill=tk.X, pady=PAD_SM)
        self._make_label(f_upd, "Id:").pack(side=tk.LEFT, padx=(0, PAD_SM))
        self._entry_upd_id = self._make_entry(f_upd, 10)
        self._entry_upd_id.pack(side=tk.LEFT, padx=PAD_SM)
        self._make_label(f_upd, "Nouveau nom:").pack(side=tk.LEFT, padx=(PAD_LG, PAD_SM))
        self._entry_upd_name = self._make_entry(f_upd, 14)
        self._entry_upd_name.pack(side=tk.LEFT, padx=PAD_SM)
        tk.Button(parent, text="Modifier", command=self._update_stop, bg=COLORS["bg_button"], fg=COLORS["fg"], font=FONTS["body"], relief=tk.FLAT, padx=PAD, pady=PAD_SM, cursor="hand2").pack(anchor=tk.W, pady=PAD)

        tk.Label(parent, text="Supprimer un arrêt", bg=COLORS["bg_panel"], fg=COLORS["accent"], font=FONTS["section"]).pack(anchor=tk.W, pady=(PAD_LG, PAD_SM))
        f_del = tk.Frame(parent, bg=COLORS["bg_panel"])
        f_del.pack(fill=tk.X, pady=PAD_SM)
        self._make_label(f_del, "Id:").pack(side=tk.LEFT, padx=(0, PAD_SM))
        self._entry_del_stop_id = self._make_entry(f_del, 10)
        self._entry_del_stop_id.pack(side=tk.LEFT, padx=PAD_SM)
        tk.Button(parent, text="Supprimer", command=self._delete_stop, bg=COLORS["error"], fg=COLORS["fg"], font=FONTS["body"], relief=tk.FLAT, padx=PAD, pady=PAD_SM, cursor="hand2").pack(anchor=tk.W, pady=PAD)

        tk.Label(parent, text="Liste des arrêts", bg=COLORS["bg_panel"], fg=COLORS["accent"], font=FONTS["section"]).pack(anchor=tk.W, pady=(PAD_LG, PAD_SM))
        self._listbox_stops = tk.Listbox(parent, height=8, bg=COLORS["bg_input"], fg=COLORS["fg"], selectbackground=COLORS["bg_primary"], font=FONTS["small"], relief=tk.FLAT)
        self._listbox_stops.pack(fill=tk.BOTH, expand=True, pady=PAD_SM)

    def _build_connections_tab(self, parent: tk.Frame) -> None:
        tk.Label(parent, text="Créer une connexion", bg=COLORS["bg_panel"], fg=COLORS["accent"], font=FONTS["section"]).pack(anchor=tk.W, pady=(0, PAD_SM))
        f = tk.Frame(parent, bg=COLORS["bg_panel"])
        f.pack(fill=tk.X, pady=PAD_SM)
        self._make_label(f, "Arrêt A:").pack(side=tk.LEFT, padx=(0, PAD_SM))
        self._entry_conn_a = self._make_entry(f, 8)
        self._entry_conn_a.pack(side=tk.LEFT, padx=PAD_SM)
        self._make_label(f, "Arrêt B:").pack(side=tk.LEFT, padx=(PAD_LG, PAD_SM))
        self._entry_conn_b = self._make_entry(f, 8)
        self._entry_conn_b.pack(side=tk.LEFT, padx=PAD_SM)
        f2 = tk.Frame(parent, bg=COLORS["bg_panel"])
        f2.pack(fill=tk.X, pady=PAD_SM)
        self._make_label(f2, "Distance:").pack(side=tk.LEFT, padx=(0, PAD_SM))
        self._entry_conn_dist = self._make_entry(f2, 8)
        self._entry_conn_dist.pack(side=tk.LEFT, padx=PAD_SM)
        self._make_label(f2, "Temps (min):").pack(side=tk.LEFT, padx=(PAD_LG, PAD_SM))
        self._entry_conn_time = self._make_entry(f2, 6)
        self._entry_conn_time.pack(side=tk.LEFT, padx=PAD_SM)
        tk.Button(parent, text="Créer connexion", command=self._add_connection, bg=COLORS["bg_button"], fg=COLORS["fg"], font=FONTS["body"], relief=tk.FLAT, padx=PAD, pady=PAD_SM, cursor="hand2").pack(anchor=tk.W, pady=PAD)

        tk.Label(parent, text="Modifier une connexion", bg=COLORS["bg_panel"], fg=COLORS["accent"], font=FONTS["section"]).pack(anchor=tk.W, pady=(PAD_LG, PAD_SM))
        fm = tk.Frame(parent, bg=COLORS["bg_panel"])
        fm.pack(fill=tk.X, pady=PAD_SM)
        self._make_label(fm, "A:").pack(side=tk.LEFT, padx=(0, PAD_SM))
        self._entry_upd_conn_a = self._make_entry(fm, 6)
        self._entry_upd_conn_a.pack(side=tk.LEFT, padx=PAD_SM)
        self._make_label(fm, "B:").pack(side=tk.LEFT, padx=(PAD_LG, PAD_SM))
        self._entry_upd_conn_b = self._make_entry(fm, 6)
        self._entry_upd_conn_b.pack(side=tk.LEFT, padx=PAD_SM)
        self._make_label(fm, "Dist:").pack(side=tk.LEFT, padx=(PAD_LG, PAD_SM))
        self._entry_upd_conn_dist = self._make_entry(fm, 5)
        self._entry_upd_conn_dist.pack(side=tk.LEFT, padx=PAD_SM)
        self._make_label(fm, "Min:").pack(side=tk.LEFT, padx=(PAD_SM, PAD_SM))
        self._entry_upd_conn_time = self._make_entry(fm, 5)
        self._entry_upd_conn_time.pack(side=tk.LEFT, padx=PAD_SM)
        tk.Button(parent, text="Modifier", command=self._update_connection, bg=COLORS["bg_button"], fg=COLORS["fg"], font=FONTS["body"], relief=tk.FLAT, padx=PAD, pady=PAD_SM, cursor="hand2").pack(anchor=tk.W, pady=PAD)

        tk.Label(parent, text="Supprimer une connexion", bg=COLORS["bg_panel"], fg=COLORS["accent"], font=FONTS["section"]).pack(anchor=tk.W, pady=(PAD_LG, PAD_SM))
        fd = tk.Frame(parent, bg=COLORS["bg_panel"])
        fd.pack(fill=tk.X, pady=PAD_SM)
        self._make_label(fd, "Arrêt A:").pack(side=tk.LEFT, padx=(0, PAD_SM))
        self._entry_del_conn_a = self._make_entry(fd, 8)
        self._entry_del_conn_a.pack(side=tk.LEFT, padx=PAD_SM)
        self._make_label(fd, "Arrêt B:").pack(side=tk.LEFT, padx=(PAD_LG, PAD_SM))
        self._entry_del_conn_b = self._make_entry(fd, 8)
        self._entry_del_conn_b.pack(side=tk.LEFT, padx=PAD_SM)
        tk.Button(parent, text="Supprimer", command=self._delete_connection, bg=COLORS["error"], fg=COLORS["fg"], font=FONTS["body"], relief=tk.FLAT, padx=PAD, pady=PAD_SM, cursor="hand2").pack(anchor=tk.W, pady=PAD)

        tk.Label(parent, text="Liste des connexions", bg=COLORS["bg_panel"], fg=COLORS["accent"], font=FONTS["section"]).pack(anchor=tk.W, pady=(PAD_LG, PAD_SM))
        self._listbox_connections = tk.Listbox(parent, height=6, bg=COLORS["bg_input"], fg=COLORS["fg"], selectbackground=COLORS["bg_primary"], font=FONTS["small"], relief=tk.FLAT)
        self._listbox_connections.pack(fill=tk.BOTH, expand=True, pady=PAD_SM)

    def _build_route_tab(self, parent: tk.Frame) -> None:
        tk.Label(parent, text="Calcul d'itinéraire", bg=COLORS["bg_panel"], fg=COLORS["accent"], font=FONTS["section"]).pack(anchor=tk.W, pady=(0, PAD_SM))
        tk.Label(parent, text="Cliquez sur un arrêt dans le graphe pour Départ puis Arrivée.", bg=COLORS["bg_panel"], fg=COLORS["fg_dim"], font=FONTS["small"]).pack(anchor=tk.W, pady=PAD_SM)
        f = tk.Frame(parent, bg=COLORS["bg_panel"])
        f.pack(fill=tk.X, pady=PAD_SM)
        self._make_label(f, "Départ:").pack(side=tk.LEFT, padx=(0, PAD_SM))
        self._entry_start = self._make_entry(f, 12)
        self._entry_start.pack(side=tk.LEFT, padx=PAD_SM)
        tk.Button(f, text="Depuis graphe", command=lambda: self._set_route_selection("start"), bg=COLORS["bg_input"], fg=COLORS["fg"], font=FONTS["small"], relief=tk.FLAT, padx=PAD_SM, pady=2, cursor="hand2").pack(side=tk.LEFT, padx=PAD_SM)
        f2 = tk.Frame(parent, bg=COLORS["bg_panel"])
        f2.pack(fill=tk.X, pady=PAD_SM)
        self._make_label(f2, "Arrivée:").pack(side=tk.LEFT, padx=(0, PAD_SM))
        self._entry_end = self._make_entry(f2, 12)
        self._entry_end.pack(side=tk.LEFT, padx=PAD_SM)
        tk.Button(f2, text="Depuis graphe", command=lambda: self._set_route_selection("end"), bg=COLORS["bg_input"], fg=COLORS["fg"], font=FONTS["small"], relief=tk.FLAT, padx=PAD_SM, pady=2, cursor="hand2").pack(side=tk.LEFT, padx=PAD_SM)
        self._make_label(parent, "Critère:").pack(anchor=tk.W, pady=(PAD_LG, PAD_SM))
        self._criteria_var = tk.StringVar(value="distance")
        tk.Radiobutton(parent, text="Distance minimale", variable=self._criteria_var, value="distance", bg=COLORS["bg_panel"], fg=COLORS["fg"], selectcolor=COLORS["bg_input"], activebackground=COLORS["bg_panel"], activeforeground=COLORS["fg"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Radiobutton(parent, text="Temps minimal", variable=self._criteria_var, value="time", bg=COLORS["bg_panel"], fg=COLORS["fg"], selectcolor=COLORS["bg_input"], activebackground=COLORS["bg_panel"], activeforeground=COLORS["fg"], font=FONTS["body"]).pack(anchor=tk.W)
        tk.Frame(parent, height=PAD).pack()
        tk.Button(parent, text="Calculer l'itinéraire", command=self._compute_route, bg=COLORS["success"], fg=COLORS["bg_dark"], font=FONTS["section"], relief=tk.FLAT, padx=PAD_LG, pady=PAD, cursor="hand2").pack(anchor=tk.W, pady=PAD)
        self._make_label(parent, text="Résultat:", bg=COLORS["bg_panel"], fg=COLORS["accent"], font=FONTS["section"]).pack(anchor=tk.W, pady=(PAD_LG, PAD_SM))
        self._result_text = tk.Text(parent, height=10, wrap=tk.WORD, bg=COLORS["bg_input"], fg=COLORS["fg"], font=FONTS["small"], relief=tk.FLAT, state=tk.DISABLED)
        self._result_text.pack(fill=tk.BOTH, expand=True, pady=PAD_SM)
        self._animate_var = tk.BooleanVar(value=True)
        tk.Checkbutton(parent, text="Animer le chemin (bonus)", variable=self._animate_var, bg=COLORS["bg_panel"], fg=COLORS["fg"], selectcolor=COLORS["bg_input"], activebackground=COLORS["bg_panel"], activeforeground=COLORS["fg"], font=FONTS["small"]).pack(anchor=tk.W, pady=PAD_SM)

    def _set_route_selection(self, which: str) -> None:
        self._selected_stop_for_route = which
        self._status(f"Cliquez sur un arrêt dans le graphe pour définir l'arrêt de {'départ' if which == 'start' else 'arrivée'}.")

    def _on_graph_stop_click(self, stop_id: str) -> None:
        if self._selected_stop_for_route == "start":
            self._entry_start.delete(0, tk.END)
            self._entry_start.insert(0, stop_id)
            self._selected_stop_for_route = None
            self._status("Départ défini. Sélectionnez maintenant l'arrivée si besoin.")
        elif self._selected_stop_for_route == "end":
            self._entry_end.delete(0, tk.END)
            self._entry_end.insert(0, stop_id)
            self._selected_stop_for_route = None
            self._status("Arrivée définie. Vous pouvez lancer le calcul.")
        else:
            self._status(f"Arrêt sélectionné : {stop_id}")

    def _status(self, msg: str) -> None:
        """Affiche un message dans la barre de statut si elle existe."""
        if hasattr(self, "_status_label"):
            self._status_label.config(text=msg)

    def _toggle_show_distances(self) -> None:
        self._graph.set_show_distances(self._show_distances_var.get())

    def _refresh_lists(self) -> None:
        self._listbox_stops.delete(0, tk.END)
        for s in self._network.list_stops():
            self._listbox_stops.insert(tk.END, f"{s.id} — {s.name}")
        self._listbox_connections.delete(0, tk.END)
        for c in self._network.list_connections():
            self._listbox_connections.insert(tk.END, str(c))
        self._graph.set_network(self._network)

    def _add_stop(self) -> None:
        sid = self._entry_stop_id.get().strip()
        name = self._entry_stop_name.get().strip()
        if not sid or not name:
            messagebox.showwarning("Champs requis", "Veuillez remplir l'id et le nom de l'arrêt.")
            return
        try:
            self._network.add_stop(Stop(id=sid, name=name))
            self._refresh_lists()
            messagebox.showinfo("Succès", f"Arrêt '{name}' ajouté.")
            self._entry_stop_id.delete(0, tk.END)
            self._entry_stop_name.delete(0, tk.END)
        except ValueError as e:
            messagebox.showerror("Erreur", str(e))

    def _update_stop(self) -> None:
        sid = self._entry_upd_id.get().strip()
        name = self._entry_upd_name.get().strip()
        if not sid:
            messagebox.showwarning("Champs requis", "Veuillez indiquer l'id de l'arrêt à modifier.")
            return
        try:
            self._network.update_stop(sid, name=name if name else None)
            self._refresh_lists()
            messagebox.showinfo("Succès", "Arrêt mis à jour.")
        except ValueError as e:
            messagebox.showerror("Erreur", str(e))

    def _delete_stop(self) -> None:
        sid = self._entry_del_stop_id.get().strip()
        if not sid:
            messagebox.showwarning("Champs requis", "Veuillez indiquer l'id de l'arrêt à supprimer.")
            return
        if not messagebox.askyesno("Confirmer", f"Supprimer l'arrêt '{sid}' et toutes ses connexions ?"):
            return
        try:
            self._network.remove_stop(sid)
            self._refresh_lists()
            messagebox.showinfo("Succès", "Arrêt supprimé.")
            self._entry_del_stop_id.delete(0, tk.END)
        except ValueError as e:
            messagebox.showerror("Erreur", str(e))

    def _add_connection(self) -> None:
        a = self._entry_conn_a.get().strip()
        b = self._entry_conn_b.get().strip()
        try:
            dist = float(self._entry_conn_dist.get().strip().replace(",", "."))
            time_val = float(self._entry_conn_time.get().strip().replace(",", "."))
        except ValueError:
            messagebox.showwarning("Saisie", "Distance et temps doivent être des nombres.")
            return
        if not a or not b:
            messagebox.showwarning("Champs requis", "Veuillez indiquer les deux arrêts.")
            return
        try:
            self._network.add_connection(Connection(stop_a=a, stop_b=b, distance=dist, duration_minutes=time_val))
            self._refresh_lists()
            messagebox.showinfo("Succès", "Connexion créée.")
            self._entry_conn_a.delete(0, tk.END)
            self._entry_conn_b.delete(0, tk.END)
            self._entry_conn_dist.delete(0, tk.END)
            self._entry_conn_time.delete(0, tk.END)
        except ValueError as e:
            messagebox.showerror("Erreur", str(e))

    def _update_connection(self) -> None:
        a = self._entry_upd_conn_a.get().strip()
        b = self._entry_upd_conn_b.get().strip()
        dist_s = self._entry_upd_conn_dist.get().strip().replace(",", ".")
        time_s = self._entry_upd_conn_time.get().strip().replace(",", ".")
        dist = float(dist_s) if dist_s else None
        time_val = float(time_s) if time_s else None
        if not a or not b:
            messagebox.showwarning("Champs requis", "Veuillez indiquer les deux arrêts.")
            return
        try:
            self._network.update_connection(a, b, distance=dist, duration_minutes=time_val)
            self._refresh_lists()
            messagebox.showinfo("Succès", "Connexion mise à jour.")
        except ValueError as e:
            messagebox.showerror("Erreur", str(e))

    def _delete_connection(self) -> None:
        a = self._entry_del_conn_a.get().strip()
        b = self._entry_del_conn_b.get().strip()
        if not a or not b:
            messagebox.showwarning("Champs requis", "Veuillez indiquer les deux arrêts.")
            return
        try:
            self._network.remove_connection(a, b)
            self._refresh_lists()
            messagebox.showinfo("Succès", "Connexion supprimée.")
            self._entry_del_conn_a.delete(0, tk.END)
            self._entry_del_conn_b.delete(0, tk.END)
        except ValueError as e:
            messagebox.showerror("Erreur", str(e))

    def _compute_route(self) -> None:
        start_id = self._entry_start.get().strip()
        end_id = self._entry_end.get().strip()
        if not start_id or not end_id:
            messagebox.showwarning("Saisie", "Veuillez indiquer l'arrêt de départ et d'arrivée.")
            return
        criteria = OptimizationCriteria.MIN_DISTANCE if self._criteria_var.get() == "distance" else OptimizationCriteria.MIN_TIME
        result = self._route_service.compute_route(start_id, end_id, criteria)
        self._display_route_result(result)
        if result.success:
            if self._animate_var.get():
                self._graph.animate_path(result.path)
            else:
                self._graph.set_highlight_path(result.path)

    def _display_route_result(self, result: RouteResult) -> None:
        self._result_text.config(state=tk.NORMAL)
        self._result_text.delete("1.0", tk.END)
        if result.success:
            path_str = " → ".join(result.path)
            self._result_text.insert(tk.END, f"Chemin : {path_str}\n\n")
            self._result_text.insert(tk.END, f"Distance totale : {result.total_distance}\n")
            self._result_text.insert(tk.END, f"Temps total : {result.total_time_minutes} min\n")
            self._result_text.insert(tk.END, f"\n{result.message}")
        else:
            self._result_text.insert(tk.END, result.message)
        self._result_text.config(state=tk.DISABLED)

    def _save_network(self) -> None:
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json"), ("Tous", "*.*")])
        if not path:
            return
        ok, msg = self._storage.save(self._network, path)
        if ok:
            messagebox.showinfo("Sauvegarde", msg)
        else:
            messagebox.showerror("Erreur", msg)

    def _load_network(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("JSON", "*.json"), ("Tous", "*.*")])
        if not path:
            return
        network, msg = self._storage.load(path)
        if network is not None:
            self._network = network
            self._route_service = RouteService(self._network)
            self._refresh_lists()
            messagebox.showinfo("Chargement", msg)
        else:
            messagebox.showerror("Erreur", msg)

    def _on_close(self) -> None:
        self._root.destroy()

    def run(self) -> None:
        """Lance la boucle principale de l'application."""
        self._refresh_lists()
        self._root.mainloop()


def run_app() -> None:
    """Point d'entrée pour lancer l'interface."""
    app = MainWindow()
    app.run()
