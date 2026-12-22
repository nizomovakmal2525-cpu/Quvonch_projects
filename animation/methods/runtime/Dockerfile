FROM mcr.microsoft.com/playwright:v1.55.0-noble
WORKDIR /app
ENV PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1
RUN npm install --ignore-scripts --no-audit --no-fund playwright@1.55.0 three@0.160.1
COPY worker.cjs .
COPY font /usr/local/share/fonts/quvonch
RUN chmod 644 /usr/local/share/fonts/quvonch/* && fc-cache -f
USER pwuser
CMD ["node","worker.cjs"]
