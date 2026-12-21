# SRE Uptime Monitor

A minimal uptime monitor with a status page, running free on GitHub Actions and GitHub Pages.

**SRE concepts:** availability (SLI), target (SLO), error budget, scheduled automation, CI/CD.

## Deploy
1. Create a public GitHub repo named `sre-uptime-monitor`.
2. In this folder, run:

       git init -b main
       git add .
       git commit -m "Initial commit"
       git remote add origin https://github.com/YOUR_USERNAME/sre-uptime-monitor.git
       git push -u origin main

3. In the repo, open Settings → Pages and set Source to **GitHub Actions**.
4. Open Actions → Uptime Monitor → Run workflow.

Status page: `https://YOUR_USERNAME.github.io/sre-uptime-monitor/`

Edit `targets.json` to monitor your own URLs.
