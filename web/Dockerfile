FROM node:24-slim AS build

WORKDIR /web
ENV NEXT_TELEMETRY_DISABLED=1

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN mkdir -p public && npm run build


FROM node:24-slim

WORKDIR /web
ENV NODE_ENV=production HOSTNAME=0.0.0.0 PORT=3000

COPY --from=build /web/.next/standalone ./
COPY --from=build /web/.next/static ./.next/static
COPY --from=build /web/public ./public

USER node

CMD ["node", "server.js"]
