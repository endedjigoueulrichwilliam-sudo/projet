# Demo CI/CD, Kubernetes et observabilite

Petite application Flask instrumentee avec Prometheus, construite et publiee par Jenkins, puis deployee sur Kubernetes. Grafana fournit un tableau de bord provisionne automatiquement.

## Contenu

- `app/` : application Flask, controles de sante et metriques Prometheus.
- `tests/` : tests unitaires executes par Jenkins avant la construction de l'image.
- `Dockerfile` : image de l'application executee avec Gunicorn.
- `Jenkinsfile` : tests, construction et publication Docker Hub, puis deploiement Kubernetes.
- `k8s/` : namespace, application, collecte de l'etat Kubernetes, Prometheus et Grafana.

## Prerequis

- Un depot Git (par exemple GitHub) et un serveur Jenkins joignable par le fournisseur Git.
- Jenkins avec Pipeline, Git, Docker Pipeline / Docker sur un agent Linux, et `kubectl` configure.
- Un agent Jenkins avec Python 3, Docker, `kubectl` et acces au cluster Kubernetes.
- Un cluster Kubernetes accessible depuis Jenkins.
- Un compte Docker Hub (ou adaptez la connexion au registre de conteneurs choisi).

## Envoyer le projet sur Git

Depuis ce dossier, creez un depot vide sur votre forge Git, puis remplacez l'URL ci-dessous :

```sh
git init -b main
git add .
git commit -m "Initial CI/CD demo"
git remote add origin https://github.com/VOTRE_COMPTE/VOTRE_DEPOT.git
git push -u origin main
```

## Personnalisation avant le premier push

1. Dans `Jenkinsfile`, remplacez `docker.io/your-dockerhub-user/ci-observabilite-demo` par le nom de votre image.
2. Dans `k8s/10-application.yaml`, remplacez l'image d'exemple par la meme image Docker Hub.
3. Dans Jenkins, creez les identifiants :
   - `dockerhub` : identifiant Jenkins de type *Username with password* pour Docker Hub.
   - `k8s-kubeconfig` : identifiant Jenkins de type *Secret file* contenant le kubeconfig du cluster.
4. Configurez un job **Multibranch Pipeline** sur votre depot et activez l'analyse du `Jenkinsfile`.
5. Pour un declenchement immediat a chaque push, configurez le webhook Git de votre fournisseur vers Jenkins (avec le plugin GitHub Branch Source pour GitHub). Le `pollSCM` du Jenkinsfile sert de secours periodique.

La branche `main` declenche la publication et le deploiement. Les branches de fonctionnalite passent les tests et construisent l'image sans la publier.
Rendez le depot d'image Docker Hub public pour que Kubernetes puisse telecharger l'image, ou configurez un `imagePullSecret` dans le namespace `ci-demo`.

## Secret Grafana

Le mot de passe n'est pas stocke dans Git. Avant le premier deploiement, creez le namespace et le secret dans le cluster (remplacez la valeur entre apostrophes) :

```sh
kubectl create namespace ci-demo
kubectl create secret generic grafana-admin --namespace ci-demo \
  --from-literal=admin-password='REMPLACER_PAR_UN_MOT_DE_PASSE_FORT'
```

Le compte Grafana est `admin`; son mot de passe est celui du secret. Ne commitez pas ce secret ni votre kubeconfig.

## Lancer localement

Avec Python 3.10+ et PowerShell :

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest
python -m flask --app app.main run
```

Ouvrez `http://127.0.0.1:5000/` et `http://127.0.0.1:5000/metrics`. Pour tester le conteneur :

```sh
docker build -t ci-observabilite-demo:local .
docker run --rm -p 8000:8000 ci-observabilite-demo:local
```

## Deploiement et verification

Apres le push, Jenkins teste, construit/pousse l'image avec le numero du build et met a jour le deploiement dans `ci-demo`. Kubernetes doit pouvoir telecharger l'image publiee.

```sh
kubectl get pods,svc -n ci-demo
kubectl port-forward -n ci-demo svc/demo-app 8000:8000
```

Dans d'autres terminaux, `http://localhost:8000/` expose l'application. Pour ouvrir les interfaces :

```sh
kubectl port-forward -n ci-demo svc/prometheus 9090:9090
kubectl port-forward -n ci-demo svc/grafana 3000:3000
```

Prometheus est sur `http://localhost:9090`; Grafana sur `http://localhost:3000`. Le tableau de bord **CI Demo** est provisionne et la source de donnees Prometheus preconfiguree. Les metriques applicatives comprennent les requetes HTTP et leur duree.

## Notes

- Jenkins doit pouvoir atteindre le registre et l'API du cluster depuis son agent.
- Les services sont de type `ClusterIP` : pour un acces public, configurez votre Ingress et TLS selon votre environnement.
- kube-state-metrics expose l'etat des pods et deployments du namespace `ci-demo`; ses droits Kubernetes sont limites a ce namespace.
- Les images Prometheus et Grafana sont versionnees dans les manifests; adaptez les versions a votre politique de maintenance.
