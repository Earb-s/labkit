from django.shortcuts import render


def index(request):
    apps = [
        {
            'name': 'Particle Packing Studio',
            'slug': 'packing',
            'description': 'Upload PSD curves, tune material parameters, and generate particle packing density predictions using the de Larrard compressible packing model.',
            'url_name': 'packing:index',
            'icon': 'layers',
            'color': '#e76f51',
            'tags': ['PSD Analysis', 'Packing Density', 'Rosin-Rammler'],
        },
        {
            'name': 'Simplex Mixture Design',
            'slug': 'simplex',
            'description': 'Design and analyze 3-component mixture experiments with ternary plots, polynomial regression models, and interactive composition tools.',
            'url_name': 'mixtures:home',
            'icon': 'triangle',
            'color': '#2a9d8f',
            'tags': ['Ternary Plot', 'Mixture Design', 'Regression'],
        },
        {
            'name': 'Calcined Clay Playground',
            'slug': 'cc-play',
            'description': 'Explore cementitious composition-response predictions with Random Forest models, slider-based parameter control, and 3D response surfaces.',
            'url_name': 'cc_play:index',
            'icon': 'spark',
            'color': '#1d3557',
            'tags': ['Machine Learning', 'Strength Prediction', '3D Surface'],
        },
        {
            'name': 'DOE Studio',
            'slug': 'doe-studio',
            'description': 'Create and analyze design-of-experiments plans with factorial, Taguchi, and response surface methods plus regression and reverse prediction.',
            'url_name': 'doe_studio:index',
            'icon': 'layers',
            'color': '#0d7a55',
            'tags': ['DOE', 'RSM', 'Regression'],
        },
    ]
    return render(request, 'home/index.html', {'apps': apps})
