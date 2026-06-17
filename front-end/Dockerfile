# ──────────────────────────────────────────────
#  Stage 1: deps
# ──────────────────────────────────────────────
FROM node:20-alpine AS deps

WORKDIR /app

COPY package.json .
RUN npm install

# ──────────────────────────────────────────────
#  Stage 2: development
# ──────────────────────────────────────────────
FROM node:20-alpine AS development

WORKDIR /app

COPY --from=deps /app/node_modules ./node_modules
COPY . .

EXPOSE 3000

CMD ["npm", "run", "dev"]

# ──────────────────────────────────────────────
#  Stage 3: production
# ──────────────────────────────────────────────
FROM node:20-alpine AS production

WORKDIR /app

COPY package.json .
RUN npm install
COPY . .
RUN npm run build

EXPOSE 3000

CMD ["npm", "start"]