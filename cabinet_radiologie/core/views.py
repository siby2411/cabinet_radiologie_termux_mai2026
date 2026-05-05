from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views.generic.base import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from django.db.models import Q, Count, Sum
from datetime import date, timedelta
from .models import *
from .forms import *

# ========== DASHBOARD ==========
class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "core/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = date.today()
        
        # Statistiques de base
        context["total_patients"] = Patient.objects.count()
        context["total_radiologues"] = Radiologue.objects.filter(actif=True).count()
        context["total_manipulateurs"] = Manipulateur.objects.filter(actif=True).count()
        context["total_rdv_ajd"] = RendezVous.objects.filter(date=today).count()
        
        # Chiffre d'affaires
        context["ca_mois"] = Facture.objects.filter(
            date_emission__month=today.month,
            date_emission__year=today.year,
            reglee=True
        ).aggregate(Sum('total_ttc'))['total_ttc__sum'] or 0
        
        # Graphique 1: Évolution des RDV (30 jours)
        rdv_dates = []
        rdv_counts = []
        for i in range(29, -1, -1):
            d = today - timedelta(days=i)
            rdv_dates.append(d.strftime("%d/%m"))
            rdv_counts.append(RendezVous.objects.filter(date=d).count())
        
        context["rdv_dates"] = rdv_dates
        context["rdv_counts"] = rdv_counts
        
        # Graphique 2: Répartition des examens
        examens_counts = RendezVous.objects.filter(
            date__month=today.month
        ).values('examen__categorie').annotate(
            total=Count('id')
        ).order_by('-total')[:6]
        
        examens_labels = []
        examens_data = []
        for item in examens_counts:
            categorie = item['examen__categorie']
            if 'IRM' in categorie:
                label = 'IRM'
            elif 'SCANNER' in categorie:
                label = 'Scanner'
            elif 'RADIO' in categorie:
                label = 'Radio'
            elif 'MAMMO' in categorie:
                label = 'Mammo'
            elif 'ECHO' in categorie:
                label = 'Écho'
            elif 'DENSITO' in categorie:
                label = 'Densito'
            else:
                label = categorie
            examens_labels.append(label)
            examens_data.append(item['total'])
        
        context["examens_labels"] = examens_labels
        context["examens_data"] = examens_data
        
        # Graphique 3: CA mensuel (6 derniers mois)
        ca_mois = []
        ca_labels = []
        for i in range(5, -1, -1):
            mois = today.month - i
            annee = today.year
            if mois <= 0:
                mois += 12
                annee -= 1
            ca = Facture.objects.filter(
                date_emission__month=mois,
                date_emission__year=annee,
                reglee=True
            ).aggregate(Sum('total_ttc'))['total_ttc__sum'] or 0
            ca_mois.append(float(ca))
            ca_labels.append(f"{mois:02d}/{annee}")
        
        context["ca_mois_labels"] = ca_labels
        context["ca_mois_data"] = ca_mois
        
        # Graphique 4: Top 5 des actes
        top_actes = RendezVous.objects.values('examen__nom').annotate(
            total=Count('id')
        ).order_by('-total')[:5]
        
        top_actes_labels = []
        top_actes_data = []
        for item in top_actes:
            top_actes_labels.append(item['examen__nom'][:20])
            top_actes_data.append(item['total'])
        
        context["top_actes_labels"] = top_actes_labels
        context["top_actes_data"] = top_actes_data
        
        # Factures impayées
        context["factures_impayees"] = Facture.objects.filter(reglee=False).count()
        context["dernieres_factures"] = Facture.objects.filter(reglee=False).order_by('-date_emission')[:5]
        
        # Prochains rendez-vous
        context["prochains_rdv"] = RendezVous.objects.filter(
            date__gte=today
        ).select_related('patient', 'examen').order_by('date', 'heure_debut')[:10]
        
        # Statistiques par spécialité
        specialites = Radiologue.objects.values_list('specialite', flat=True).distinct()
        stats = []
        for specialite in specialites:
            if specialite:
                radiologues = Radiologue.objects.filter(specialite=specialite)
                rdvs = RendezVous.objects.filter(
                    radiologue__in=radiologues,
                    date__month=today.month
                )
                nb_rdv = rdvs.count()
                ca = sum(rdv.examen.tarif for rdv in rdvs if rdv.statut == 'termine')
                performance = min(100, int((nb_rdv / 20) * 100)) if nb_rdv > 0 else 0
                
                stats.append({
                    'specialite': specialite,
                    'nb_rdv': nb_rdv,
                    'ca': ca,
                    'radiologue': radiologues.first().user.last_name if radiologues.exists() else '-',
                    'performance': performance
                })
        
        context["stats_specialites"] = stats
        
        return context

# ========== PATIENTS ==========
class PatientListView(LoginRequiredMixin, ListView):
    model = Patient
    template_name = 'core/patient_list.html'
    context_object_name = 'patients'
    paginate_by = 20

    def get_queryset(self):
        return Patient.objects.all().select_related('user')

class PatientCreateView(LoginRequiredMixin, CreateView):
    model = Patient
    form_class = PatientForm
    template_name = 'core/patient_form.html'
    success_url = reverse_lazy('core:patient_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_fields'] = True
        return context
    
    def form_valid(self, form):
        user = User.objects.create_user(
            username=self.request.POST.get('email') or f"patient_{self.request.POST.get('first_name').lower()}_{self.request.POST.get('last_name').lower()}",
            email=self.request.POST.get('email'),
            first_name=self.request.POST.get('first_name'),
            last_name=self.request.POST.get('last_name'),
            phone=self.request.POST.get('phone'),
            role='patient'
        )
        user.set_unusable_password()
        user.save()
        
        form.instance.user = user
        messages.success(self.request, "Patient créé avec succès")
        return super().form_valid(form)

class PatientDetailView(LoginRequiredMixin, DetailView):
    model = Patient
    template_name = 'core/patient_detail.html'
    context_object_name = 'patient'

class PatientUpdateView(LoginRequiredMixin, UpdateView):
    model = Patient
    form_class = PatientForm
    template_name = 'core/patient_form.html'
    success_url = reverse_lazy('core:patient_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_fields'] = True
        if self.object.user:
            context['first_name'] = self.object.user.first_name
            context['last_name'] = self.object.user.last_name
            context['phone'] = self.object.user.phone
            context['email'] = self.object.user.email
        return context
    
    def form_valid(self, form):
        user = self.object.user
        user.first_name = self.request.POST.get('first_name')
        user.last_name = self.request.POST.get('last_name')
        user.phone = self.request.POST.get('phone')
        user.email = self.request.POST.get('email')
        user.save()
        messages.success(self.request, "Patient modifié avec succès")
        return super().form_valid(form)

class PatientDeleteView(LoginRequiredMixin, DeleteView):
    model = Patient
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:patient_list')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Patient supprimé")
        return super().delete(request, *args, **kwargs)

# ========== RADIOLOGUES ==========
class RadiologueListView(LoginRequiredMixin, ListView):
    model = Radiologue
    template_name = 'core/radiologue_list.html'
    context_object_name = 'radiologues'

class RadiologueCreateView(LoginRequiredMixin, CreateView):
    model = Radiologue
    form_class = RadiologueForm
    template_name = 'core/radiologue_form.html'
    success_url = reverse_lazy('core:radiologue_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_fields'] = True
        return context
    
    def form_valid(self, form):
        user = User.objects.create_user(
            username=self.request.POST.get('email') or f"radio_{self.request.POST.get('first_name').lower()}_{self.request.POST.get('last_name').lower()}",
            email=self.request.POST.get('email'),
            first_name=self.request.POST.get('first_name'),
            last_name=self.request.POST.get('last_name'),
            phone=self.request.POST.get('phone'),
            role='radiologue'
        )
        user.set_password('radio123')
        user.save()
        
        form.instance.user = user
        messages.success(self.request, "Radiologue créé avec succès")
        return super().form_valid(form)

class RadiologueDetailView(LoginRequiredMixin, DetailView):
    model = Radiologue
    template_name = 'core/radiologue_detail.html'
    context_object_name = 'radiologue'

class RadiologueUpdateView(LoginRequiredMixin, UpdateView):
    model = Radiologue
    form_class = RadiologueForm
    template_name = 'core/radiologue_form.html'
    success_url = reverse_lazy('core:radiologue_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_fields'] = True
        if self.object.user:
            context['first_name'] = self.object.user.first_name
            context['last_name'] = self.object.user.last_name
            context['phone'] = self.object.user.phone
            context['email'] = self.object.user.email
        return context
    
    def form_valid(self, form):
        user = self.object.user
        user.first_name = self.request.POST.get('first_name')
        user.last_name = self.request.POST.get('last_name')
        user.phone = self.request.POST.get('phone')
        user.email = self.request.POST.get('email')
        user.save()
        messages.success(self.request, "Radiologue modifié avec succès")
        return super().form_valid(form)

class RadiologueDeleteView(LoginRequiredMixin, DeleteView):
    model = Radiologue
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:radiologue_list')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Radiologue supprimé")
        return super().delete(request, *args, **kwargs)

# ========== MANIPULATEURS ==========
class ManipulateurListView(LoginRequiredMixin, ListView):
    model = Manipulateur
    template_name = 'core/manipulateur_list.html'
    context_object_name = 'manipulateurs'

class ManipulateurCreateView(LoginRequiredMixin, CreateView):
    model = Manipulateur
    form_class = ManipulateurForm
    template_name = 'core/manipulateur_form.html'
    success_url = reverse_lazy('core:manipulateur_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_fields'] = True
        return context
    
    def form_valid(self, form):
        user = User.objects.create_user(
            username=self.request.POST.get('email') or f"manip_{self.request.POST.get('first_name').lower()}_{self.request.POST.get('last_name').lower()}",
            email=self.request.POST.get('email'),
            first_name=self.request.POST.get('first_name'),
            last_name=self.request.POST.get('last_name'),
            phone=self.request.POST.get('phone'),
            role='manipulateur'
        )
        user.set_password('manip123')
        user.save()
        
        form.instance.user = user
        messages.success(self.request, "Manipulateur créé avec succès")
        return super().form_valid(form)

class ManipulateurDetailView(LoginRequiredMixin, DetailView):
    model = Manipulateur
    template_name = 'core/manipulateur_detail.html'
    context_object_name = 'manipulateur'

class ManipulateurUpdateView(LoginRequiredMixin, UpdateView):
    model = Manipulateur
    form_class = ManipulateurForm
    template_name = 'core/manipulateur_form.html'
    success_url = reverse_lazy('core:manipulateur_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_fields'] = True
        if self.object.user:
            context['first_name'] = self.object.user.first_name
            context['last_name'] = self.object.user.last_name
            context['phone'] = self.object.user.phone
            context['email'] = self.object.user.email
        return context
    
    def form_valid(self, form):
        user = self.object.user
        user.first_name = self.request.POST.get('first_name')
        user.last_name = self.request.POST.get('last_name')
        user.phone = self.request.POST.get('phone')
        user.email = self.request.POST.get('email')
        user.save()
        messages.success(self.request, "Manipulateur modifié avec succès")
        return super().form_valid(form)

class ManipulateurDeleteView(LoginRequiredMixin, DeleteView):
    model = Manipulateur
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:manipulateur_list')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Manipulateur supprimé")
        return super().delete(request, *args, **kwargs)

# ========== EXAMENS ==========
class ExamenListView(LoginRequiredMixin, ListView):
    model = Examen
    template_name = 'core/examen_list.html'
    context_object_name = 'examens'

class ExamenCreateView(LoginRequiredMixin, CreateView):
    model = Examen
    form_class = ExamenForm
    template_name = 'core/examen_form.html'
    success_url = reverse_lazy('core:examen_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Examen créé avec succès")
        return super().form_valid(form)

class ExamenDetailView(LoginRequiredMixin, DetailView):
    model = Examen
    template_name = 'core/examen_detail.html'
    context_object_name = 'examen'

class ExamenUpdateView(LoginRequiredMixin, UpdateView):
    model = Examen
    form_class = ExamenForm
    template_name = 'core/examen_form.html'
    success_url = reverse_lazy('core:examen_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Examen modifié avec succès")
        return super().form_valid(form)

class ExamenDeleteView(LoginRequiredMixin, DeleteView):
    model = Examen
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:examen_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Examen supprimé")
        return super().delete(request, *args, **kwargs)

# ========== ÉQUIPEMENTS ==========
class EquipementListView(LoginRequiredMixin, ListView):
    model = Equipement
    template_name = 'core/equipement_list.html'
    context_object_name = 'equipements'

class EquipementCreateView(LoginRequiredMixin, CreateView):
    model = Equipement
    form_class = EquipementForm
    template_name = 'core/equipement_form.html'
    success_url = reverse_lazy('core:equipement_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Équipement créé avec succès")
        return super().form_valid(form)

class EquipementDetailView(LoginRequiredMixin, DetailView):
    model = Equipement
    template_name = 'core/equipement_detail.html'
    context_object_name = 'equipement'

class EquipementUpdateView(LoginRequiredMixin, UpdateView):
    model = Equipement
    form_class = EquipementForm
    template_name = 'core/equipement_form.html'
    success_url = reverse_lazy('core:equipement_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Équipement modifié avec succès")
        return super().form_valid(form)

class EquipementDeleteView(LoginRequiredMixin, DeleteView):
    model = Equipement
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:equipement_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Équipement supprimé")
        return super().delete(request, *args, **kwargs)

# ========== RENDEZ-VOUS ==========
class RendezVousListView(LoginRequiredMixin, ListView):
    model = RendezVous
    template_name = 'core/rdv_list.html'
    context_object_name = 'rdvs'
    
    def get_queryset(self):
        return RendezVous.objects.all().select_related('patient', 'examen').order_by('-date', '-heure_debut')

class RendezVousCreateView(LoginRequiredMixin, CreateView):
    model = RendezVous
    form_class = RendezVousForm
    template_name = 'core/rdv_form.html'
    success_url = reverse_lazy('core:rdv_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patients'] = Patient.objects.all().select_related('user')
        context['examens'] = Examen.objects.filter(actif=True)
        context['radiologues'] = Radiologue.objects.filter(actif=True).select_related('user')
        context['manipulateurs'] = Manipulateur.objects.filter(actif=True).select_related('user')
        context['equipements'] = Equipement.objects.filter(statut='OPERATIONNEL')
        return context
    
    def form_valid(self, form):
        messages.success(self.request, "Rendez-vous créé avec succès")
        return super().form_valid(form)

class RendezVousDetailView(LoginRequiredMixin, DetailView):
    model = RendezVous
    template_name = 'core/rdv_detail.html'
    context_object_name = 'rdv'

class RendezVousUpdateView(LoginRequiredMixin, UpdateView):
    model = RendezVous
    form_class = RendezVousForm
    template_name = 'core/rdv_form.html'
    success_url = reverse_lazy('core:rdv_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patients'] = Patient.objects.all().select_related('user')
        context['examens'] = Examen.objects.filter(actif=True)
        context['radiologues'] = Radiologue.objects.filter(actif=True).select_related('user')
        context['manipulateurs'] = Manipulateur.objects.filter(actif=True).select_related('user')
        context['equipements'] = Equipement.objects.filter(statut='OPERATIONNEL')
        return context
    
    def form_valid(self, form):
        messages.success(self.request, "Rendez-vous modifié avec succès")
        return super().form_valid(form)

class RendezVousCancelView(LoginRequiredMixin, View):
    def post(self, request, pk):
        rdv = get_object_or_404(RendezVous, pk=pk)
        rdv.statut = 'annule'
        rdv.save()
        messages.success(request, "Rendez-vous annulé")
        return redirect('core:rdv_list')

# ========== FACTURES ==========
class FactureListView(LoginRequiredMixin, ListView):
    model = Facture
    template_name = 'core/facture_list.html'
    context_object_name = 'factures'

class FactureCreateView(LoginRequiredMixin, CreateView):
    model = Facture
    form_class = FactureForm
    template_name = 'core/facture_form.html'
    success_url = reverse_lazy('core:facture_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Facture créée avec succès")
        return super().form_valid(form)

class FactureDetailView(LoginRequiredMixin, DetailView):
    model = Facture
    template_name = 'core/facture_detail.html'
    context_object_name = 'facture'

class FactureUpdateView(LoginRequiredMixin, UpdateView):
    model = Facture
    form_class = FactureForm
    template_name = 'core/facture_form.html'
    success_url = reverse_lazy('core:facture_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Facture modifiée avec succès")
        return super().form_valid(form)

class FactureDeleteView(LoginRequiredMixin, DeleteView):
    model = Facture
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:facture_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Facture supprimée")
        return super().delete(request, *args, **kwargs)

# ========== PAIEMENTS ==========
class PaiementCreateView(LoginRequiredMixin, CreateView):
    model = Paiement
    form_class = PaiementForm
    template_name = 'core/paiement_form.html'
    success_url = reverse_lazy('core:facture_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Paiement enregistré avec succès")
        return super().form_valid(form)

# ========== PRÉSENCES ==========
class PresenceListView(LoginRequiredMixin, ListView):
    model = Presence
    template_name = 'core/presence_list.html'
    context_object_name = 'presences'

class PresenceCreateView(LoginRequiredMixin, CreateView):
    model = Presence
    form_class = PresenceForm
    template_name = 'core/presence_form.html'
    success_url = reverse_lazy('core:presence_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Présence enregistrée avec succès")
        return super().form_valid(form)

class PresenceUpdateView(LoginRequiredMixin, UpdateView):
    model = Presence
    form_class = PresenceForm
    template_name = 'core/presence_form.html'
    success_url = reverse_lazy('core:presence_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Présence modifiée avec succès")
        return super().form_valid(form)

# ========== TYPES DE TRAITEMENT ==========
class TypeTraitementListView(LoginRequiredMixin, ListView):
    model = TypeTraitement
    template_name = 'core/type_traitement_list.html'
    context_object_name = 'types'

class TypeTraitementCreateView(LoginRequiredMixin, CreateView):
    model = TypeTraitement
    fields = ['nom', 'categorie', 'code_acte', 'tarif', 'duree_estimee', 'description', 
              'preparation', 'contre_indications', 'materiel_necessaire', 'produit_contraste', 'actif']
    template_name = 'core/type_traitement_form.html'
    success_url = reverse_lazy('core:type_traitement_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Type de traitement créé avec succès")
        return super().form_valid(form)

class TypeTraitementUpdateView(LoginRequiredMixin, UpdateView):
    model = TypeTraitement
    fields = ['nom', 'categorie', 'code_acte', 'tarif', 'duree_estimee', 'description', 
              'preparation', 'contre_indications', 'materiel_necessaire', 'produit_contraste', 'actif']
    template_name = 'core/type_traitement_form.html'
    success_url = reverse_lazy('core:type_traitement_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Type de traitement modifié avec succès")
        return super().form_valid(form)

class TypeTraitementDeleteView(LoginRequiredMixin, DeleteView):
    model = TypeTraitement
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:type_traitement_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Type de traitement supprimé")
        return super().delete(request, *args, **kwargs)

# ========== INTERPRÉTATIONS ==========
class InterpretationCreateView(LoginRequiredMixin, CreateView):
    model = Interpretation
    fields = ['constatations', 'conclusion', 'recommandations', 'score_birade', 
              'score_tirard', 'mesure_principale', 'compte_rendu_pdf', 'images_cles']
    template_name = 'core/interpretation_form.html'
    
    def dispatch(self, request, *args, **kwargs):
        self.rendezvous = get_object_or_404(RendezVous, pk=kwargs['rdv_pk'])
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        form.instance.rendezvous = self.rendezvous
        try:
            form.instance.radiologue = Radiologue.objects.get(user=self.request.user)
        except Radiologue.DoesNotExist:
            form.instance.radiologue = Radiologue.objects.first()
        messages.success(self.request, "Interprétation enregistrée avec succès")
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('core:rdv_detail', kwargs={'pk': self.rendezvous.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['rendezvous'] = self.rendezvous
        return context

# ========== COMPTES RENDUS ==========
class CompteRenduCreateView(LoginRequiredMixin, CreateView):
    model = CompteRendu
    fields = ['indication', 'technique', 'comparaison', 'resultats', 'conclusion', 'recommandations', 'document_pdf', 'images']
    template_name = 'core/compte_rendu_form.html'
    
    def dispatch(self, request, *args, **kwargs):
        self.rendezvous = get_object_or_404(RendezVous, pk=kwargs['rdv_pk'])
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        form.instance.rendezvous = self.rendezvous
        try:
            form.instance.radiologue = Radiologue.objects.get(user=self.request.user)
        except Radiologue.DoesNotExist:
            form.instance.radiologue = Radiologue.objects.first()
        messages.success(self.request, "Compte rendu créé avec succès")
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('core:rdv_detail', kwargs={'pk': self.rendezvous.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['rendezvous'] = self.rendezvous
        return context

# ========== RAPPORT FINANCIER PDF ==========
from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import io

class RapportFinancierView(LoginRequiredMixin, View):
    def get(self, request):
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Titre
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1,
            textColor=colors.HexColor('#0055a5')
        )
        
        elements.append(Paragraph("CABINET DE RADIOLOGIE", title_style))
        elements.append(Paragraph("Rapport Financier", styles['Heading2']))
        elements.append(Paragraph(f"Période: {date.today().strftime('%B %Y')}", styles['Normal']))
        elements.append(Spacer(1, 0.5*inch))
        
        # Calculer les statistiques
        today = date.today()
        mois = today.month
        annee = today.year
        
        ca_mensuel = Facture.objects.filter(
            date_emission__month=mois,
            date_emission__year=annee,
            reglee=True
        ).aggregate(Sum('total_ttc'))['total_ttc__sum'] or 0
        
        ca_annuel = Facture.objects.filter(
            date_emission__year=annee,
            reglee=True
        ).aggregate(Sum('total_ttc'))['total_ttc__sum'] or 0
        
        nb_rdv_mois = RendezVous.objects.filter(date__month=mois, date__year=annee).count()
        nb_rdv_annuel = RendezVous.objects.filter(date__year=annee).count()
        
        top_patients = Facture.objects.filter(
            date_emission__year=annee
        ).values('patient__user__first_name', 'patient__user__last_name').annotate(
            total=Sum('total_ttc')
        ).order_by('-total')[:5]
        
        top_examens = RendezVous.objects.filter(
            date__year=annee
        ).values('examen__nom').annotate(
            total=Count('id')
        ).order_by('-total')[:5]
        
        # Tableau récapitulatif
        data = [
            ['Indicateur', 'Mensuel', 'Annuel'],
            ['Chiffre d\'affaires', f"{ca_mensuel:,.0f} FCFA", f"{ca_annuel:,.0f} FCFA"],
            ['Rendez-vous', str(nb_rdv_mois), str(nb_rdv_annuel)],
            ['Moyenne par jour', f"{nb_rdv_mois//30}", f"{nb_rdv_annuel//365}"],
        ]
        
        table = Table(data, colWidths=[200, 150, 150])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0055a5')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(Paragraph("Récapitulatif financier", styles['Heading3']))
        elements.append(Spacer(1, 0.2*inch))
        elements.append(table)
        elements.append(Spacer(1, 0.5*inch))
        
        # Top patients
        elements.append(Paragraph("Top 5 patients (CA généré)", styles['Heading3']))
        elements.append(Spacer(1, 0.2*inch))
        
        patient_data = [['Patient', 'Montant total']]
        for p in top_patients:
            patient_data.append([
                f"{p['patient__user__first_name']} {p['patient__user__last_name']}",
                f"{p['total']:,.0f} FCFA"
            ])
        
        patient_table = Table(patient_data, colWidths=[250, 150])
        patient_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#28a745')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(patient_table)
        elements.append(Spacer(1, 0.5*inch))
        
        # Top examens
        elements.append(Paragraph("Top 5 examens pratiqués", styles['Heading3']))
        elements.append(Spacer(1, 0.2*inch))
        
        examen_data = [['Examen', 'Nombre']]
        for e in top_examens:
            examen_data.append([e['examen__nom'], str(e['total'])])
        
        examen_table = Table(examen_data, colWidths=[300, 100])
        examen_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dc3545')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(examen_table)
        elements.append(Spacer(1, 0.5*inch))
        
        # Pied de page
        elements.append(Paragraph(f"Rapport généré le {date.today().strftime('%d/%m/%Y à %H:%M')}", styles['Italic']))
        
        doc.build(elements)
        
        pdf = buffer.getvalue()
        buffer.close()
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="rapport_financier_{date.today().strftime("%Y%m%d")}.pdf"'
        response.write(pdf)
        
        return response
