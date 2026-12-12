
# Stage 1: Builder
FROM node:22-alpine AS builder

WORKDIR /app

COPY app.js .

# Stage 2: Production
FROM node:22-alpine AS production

WORKDIR /app

COPY --from=builder /app/app.js .

# Create non-root user
USER node

EXPOSE 3000

CMD ["node", "app.js"]

