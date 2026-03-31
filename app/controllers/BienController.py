
from flask import render_template, request, redirect, url_for, session, flash
from app import app
from app.services.BienService import BienService
import os


class BienController:
        
    @app.route('/')
    def biens():
        filters = {
            "ville":         request.args.get('ville'),
            "quartier":      request.args.get('quartier'),
            "type":          request.args.get('type'),
            "type_location": request.args.get('type_location'),
            "loyer_min":     request.args.get('loyer_min'),
            "loyer_max":     request.args.get('loyer_max'),
            "surface_min":   request.args.get('surface_min'),
            "nb_chambres":   request.args.get('nb_chambres'),
            "disponible":    1
        }
        # on retire les None pour ne pas polluer la requête
        filters = {k: v for k, v in filters.items() if v is not None}
        bienService = BienService()
        biens = bienService.searchBiens(filters)
        return render_template('index.html', biens=biens, filters=filters)

    # ── DÉTAIL ────────────────────────────────────────────────────────────────────

    @app.route('/biens/<int:bien_id>')
    def bien_detail(bien_id):
        try:
            bienService = BienService()
            bien = bienService.getBienById(bien_id)
            return render_template('biens/detail.html', bien=bien)
        except ValueError:
            flash("Bien introuvable", "danger")
            return redirect(url_for('biens'))

    # ── AJOUT ─────────────────────────────────────────────────────────────────────

    @app.route('/biens/ajouter', methods=['GET', 'POST'])
    def bien_ajouter():
        # if 'user_id' not in session:
        #     return redirect(url_for('biens'))
        # if session.get('role') not in ('proprietaire', 'admin'):
        #     flash("Accès réservé aux propriétaires", "danger")
        #     return redirect(url_for('biens'))

        if request.method == 'POST':
            try:
                form_data = request.form.to_dict()
                # form_data['id_proprietaire'] = session['user_id']

                # récupération des photos
                photos = []
                for file in request.files.getlist('photos'):
                    if file.filename:
                        filepath = os.path.join('static/img', file.filename)
                        file.save(os.path.join(app.root_path, filepath))
                        photos.append(filepath)

                # récupération de l'adresse
                adresse = {
                    "rue":        form_data.pop('rue', None),
                    "ville":      form_data.pop('ville', None),
                    "quartier":   form_data.pop('quartier', None),
                    "code_postal": form_data.pop('code_postal', None),
                    "pays":       form_data.pop('pays', 'Cameroun'),
                    "latitude":   form_data.pop('latitude', None),
                    "longitude":  form_data.pop('longitude', None),
                }
                bienService = BienService()
                bienService.addBien(form_data, photos=photos, adresse=adresse)
                flash("Bien ajouté avec succès ✅", "success")
                return redirect(url_for('biens'))

            except ValueError as e:
                flash(str(e), "danger")

        return render_template('ajouter.html')

    # ── MODIFICATION ──────────────────────────────────────────────────────────────

    @app.route('/biens/<int:bien_id>/modifier', methods=['GET', 'POST'])
    def bien_modifier(bien_id):
        if 'user_id' not in session:
            return redirect(url_for('login'))

        try:
            bienService = BienService()
            bien = bienService.getBienById(bien_id)
        except ValueError:
            flash("Bien introuvable", "danger")
            return redirect(url_for('biens'))

        # seul le propriétaire ou l'admin peut modifier
        if bien.id_proprietaire != session['user_id'] and session.get('role') != 'admin':
            flash("Accès non autorisé", "danger")
            return redirect(url_for('biens'))

        if request.method == 'POST':
            try:
                form_data = request.form.to_dict()

                photos = None
                files = request.files.getlist('photos')
                if any(f.filename for f in files):
                    photos = []
                    for file in files:
                        if file.filename:
                            filepath = os.path.join('static/uploads', file.filename)
                            file.save(os.path.join(app.root_path, filepath))
                            photos.append(filepath)

                adresse = None
                if form_data.get('ville'):
                    adresse = {
                        "rue":        form_data.pop('rue', None),
                        "ville":      form_data.pop('ville', None),
                        "quartier":   form_data.pop('quartier', None),
                        "code_postal": form_data.pop('code_postal', None),
                        "pays":       form_data.pop('pays', 'Cameroun'),
                        "latitude":   form_data.pop('latitude', None),
                        "longitude":  form_data.pop('longitude', None),
                    }

                bienService.updateBien(bien_id, form_data, photos=photos, adresse=adresse)
                flash("Bien modifié avec succès ✅", "success")
                return redirect(url_for('bien_detail', bien_id=bien_id))

            except ValueError as e:
                flash(str(e), "danger")

        return render_template('index.html', bien=bien)

    # ── SUPPRESSION ───────────────────────────────────────────────────────────────

    @app.route('/biens/<int:bien_id>/supprimer', methods=['POST'])
    def bien_supprimer(bien_id):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        try:
            bienService = BienService()
            bien = bienService.getBienById(bien_id)
            if bien.id_proprietaire != session['user_id'] and session.get('role') != 'admin':
                flash("Accès non autorisé", "danger")
                return redirect(url_for('biens'))
            bienService.deleteBien(bien_id)
            flash("Bien supprimé ✅", "success")
        except ValueError as e:
            flash(str(e), "danger")
        return redirect(url_for('biens'))