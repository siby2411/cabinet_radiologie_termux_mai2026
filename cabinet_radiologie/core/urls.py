from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    
    # Patients
    path('patients/', views.PatientListView.as_view(), name='patient_list'),
    path('patients/ajouter/', views.PatientCreateView.as_view(), name='patient_create'),
    path('patients/<int:pk>/', views.PatientDetailView.as_view(), name='patient_detail'),
    path('patients/<int:pk>/modifier/', views.PatientUpdateView.as_view(), name='patient_update'),
    path('patients/<int:pk>/supprimer/', views.PatientDeleteView.as_view(), name='patient_delete'),
    
    # Radiologues
    path('radiologues/', views.RadiologueListView.as_view(), name='radiologue_list'),
    path('radiologues/ajouter/', views.RadiologueCreateView.as_view(), name='radiologue_create'),
    path('radiologues/<int:pk>/', views.RadiologueDetailView.as_view(), name='radiologue_detail'),
    path('radiologues/<int:pk>/modifier/', views.RadiologueUpdateView.as_view(), name='radiologue_update'),
    path('radiologues/<int:pk>/supprimer/', views.RadiologueDeleteView.as_view(), name='radiologue_delete'),
    
    # Manipulateurs
    path('manipulateurs/', views.ManipulateurListView.as_view(), name='manipulateur_list'),
    path('manipulateurs/ajouter/', views.ManipulateurCreateView.as_view(), name='manipulateur_create'),
    path('manipulateurs/<int:pk>/', views.ManipulateurDetailView.as_view(), name='manipulateur_detail'),
    path('manipulateurs/<int:pk>/modifier/', views.ManipulateurUpdateView.as_view(), name='manipulateur_update'),
    path('manipulateurs/<int:pk>/supprimer/', views.ManipulateurDeleteView.as_view(), name='manipulateur_delete'),
    
    # Examens
    path('examens/', views.ExamenListView.as_view(), name='examen_list'),
    path('examens/ajouter/', views.ExamenCreateView.as_view(), name='examen_create'),
    path('examens/<int:pk>/', views.ExamenDetailView.as_view(), name='examen_detail'),
    path('examens/<int:pk>/modifier/', views.ExamenUpdateView.as_view(), name='examen_update'),
    path('examens/<int:pk>/supprimer/', views.ExamenDeleteView.as_view(), name='examen_delete'),
    
    # Équipements
    path('equipements/', views.EquipementListView.as_view(), name='equipement_list'),
    path('equipements/ajouter/', views.EquipementCreateView.as_view(), name='equipement_create'),
    path('equipements/<int:pk>/', views.EquipementDetailView.as_view(), name='equipement_detail'),
    path('equipements/<int:pk>/modifier/', views.EquipementUpdateView.as_view(), name='equipement_update'),
    path('equipements/<int:pk>/supprimer/', views.EquipementDeleteView.as_view(), name='equipement_delete'),
    
    # Rendez-vous
    path('rendezvous/', views.RendezVousListView.as_view(), name='rdv_list'),
    path('rendezvous/ajouter/', views.RendezVousCreateView.as_view(), name='rdv_create'),
    path('rendezvous/<int:pk>/', views.RendezVousDetailView.as_view(), name='rdv_detail'),
    path('rendezvous/<int:pk>/modifier/', views.RendezVousUpdateView.as_view(), name='rdv_update'),
    path('rendezvous/<int:pk>/annuler/', views.RendezVousCancelView.as_view(), name='rdv_cancel'),
    
    # Factures
    path('factures/', views.FactureListView.as_view(), name='facture_list'),
    path('factures/ajouter/', views.FactureCreateView.as_view(), name='facture_create'),
    path('factures/<int:pk>/', views.FactureDetailView.as_view(), name='facture_detail'),
    path('factures/<int:pk>/modifier/', views.FactureUpdateView.as_view(), name='facture_update'),
    path('factures/<int:pk>/supprimer/', views.FactureDeleteView.as_view(), name='facture_delete'),
    
    # Paiements
    path('paiements/ajouter/', views.PaiementCreateView.as_view(), name='paiement_create'),
    
    # Présences
    path('presences/', views.PresenceListView.as_view(), name='presence_list'),
    path('presences/ajouter/', views.PresenceCreateView.as_view(), name='presence_create'),
    path('presences/<int:pk>/modifier/', views.PresenceUpdateView.as_view(), name='presence_update'),
    
    # Types de traitement
    path('traitements/', views.TypeTraitementListView.as_view(), name='type_traitement_list'),
    path('traitements/ajouter/', views.TypeTraitementCreateView.as_view(), name='type_traitement_create'),
    path('traitements/<int:pk>/modifier/', views.TypeTraitementUpdateView.as_view(), name='type_traitement_update'),
    path('traitements/<int:pk>/supprimer/', views.TypeTraitementDeleteView.as_view(), name='type_traitement_delete'),
    
    # Interprétations
    path('rendezvous/<int:rdv_pk>/interpretation/', views.InterpretationCreateView.as_view(), name='interpretation_create'),
    
    # Comptes rendus (ancien)
    path('rendezvous/<int:rdv_pk>/compte-rendu/', views.CompteRenduCreateView.as_view(), name='compte_rendu_create'),
    
    # Rapport financier
    path('rapport-financier/', views.RapportFinancierView.as_view(), name='rapport_financier'),
]
