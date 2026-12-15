# 24: zca-js syncMessages ("dong bo") needs zstd in node:zlib (Node >= 22.15)
FROM node:24-slim

ENV TZ=Asia/Ho_Chi_Minh
WORKDIR /app

COPY package.json ./
RUN npm install --omit=dev

COPY bot.js ./

CMD ["node", "bot.js"]
