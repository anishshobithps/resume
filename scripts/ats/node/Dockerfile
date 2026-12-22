ARG NODE_IMAGE=node:22-alpine@sha256:83d923b3c7447fd998cbada9d918d67f64efc7375a104f4ce681f0e8cd496400

FROM ${NODE_IMAGE} AS sources
ARG OPENRESUME_COMMIT=4f8255a2c763479837f69f1dccf2a3338730cd79
ARG ATS_SCREENER_COMMIT=2b0fed2049fc25f37d83c6285a1a013ed72803b1
ARG NODE_RESUME_PARSER_COMMIT=4acba5f1db62395f744b7eba700d18026ff01189
RUN apk add --no-cache git
WORKDIR /src
RUN git init -q openresume \
  && git -C openresume fetch -q --depth 1 https://github.com/xitanggg/open-resume.git "$OPENRESUME_COMMIT" \
  && git -C openresume checkout -q FETCH_HEAD
RUN git init -q ats-screener \
  && git -C ats-screener fetch -q --depth 1 https://github.com/sunnypatell/ats-screener.git "$ATS_SCREENER_COMMIT" \
  && git -C ats-screener checkout -q FETCH_HEAD
RUN git init -q node-resume-parser \
  && git -C node-resume-parser fetch -q --depth 1 https://github.com/perminder-klair/resume-parser.git "$NODE_RESUME_PARSER_COMMIT" \
  && git -C node-resume-parser checkout -q FETCH_HEAD

FROM sources AS bundles
WORKDIR /build
COPY build/package.json build/package-lock.json ./
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY build/*.mjs ./
RUN node bundle.mjs

FROM sources AS node-resume-parser
WORKDIR /src/node-resume-parser
RUN yarn install --production --frozen-lockfile --ignore-scripts --non-interactive \
  && rm -rf .git files node_modules/request
COPY stubs/request node_modules/request

FROM ${NODE_IMAGE} AS modules
WORKDIR /app
COPY runtime/package.json runtime/package-lock.json ./
RUN npm ci --ignore-scripts --omit=optional --no-audit --no-fund \
  && find node_modules -name "*.map" -delete
COPY stubs/canvas node_modules/canvas

FROM ${NODE_IMAGE}
RUN apk add --no-cache poppler-utils
WORKDIR /app
COPY --from=modules /app/node_modules ./node_modules
COPY --from=node-resume-parser /src/node-resume-parser ./node-resume-parser
COPY --from=bundles /out ./dist
COPY runtime/ ./
USER node
ENTRYPOINT ["node", "run.mjs"]
CMD ["/in/resume.pdf"]
