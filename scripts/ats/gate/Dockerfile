# syntax=docker/dockerfile:1.7
FROM eclipse-temurin:8-jdk-jammy@sha256:344241fcf1067fbe3ffd75292359fc2768732443c7065b0864c68d5bf89fb8cd AS build
ADD https://github.com/antonydeepak/ResumeParser.git#3f225133c2c658a988fbecbd03f8e779cae2843c /src
COPY GateBench.java /build/GateBench.java
RUN mkdir -p /app/ResumeTransducer /app/wrapper \
 && cp -r /src/LICENSE /src/GATEFiles /src/JAPEGrammars /src/ANNIEGazetterFiles /app/ \
 && cp -r /src/ResumeTransducer/bin /src/ResumeTransducer/lib /app/ResumeTransducer/ \
 && rm -rf /app/GATEFiles/plugins/*/doc /app/GATEFiles/plugins/*/src /app/GATEFiles/lib/*.html /app/GATEFiles/lib/*.css \
 && javac -encoding UTF-8 -d /app/wrapper -cp '/app/ResumeTransducer/bin/*:/app/ResumeTransducer/lib/*' /build/GateBench.java

FROM eclipse-temurin:8-jre-jammy@sha256:39e88709ef8f55a5d0f5440644a8b202df71495da7a8276945cde80a19969e74
RUN useradd --create-home --uid 10001 bench
COPY --from=build /app /app
ENV GATE_HOME=../GATEFiles
USER bench
WORKDIR /app/ResumeTransducer
ENTRYPOINT ["java", "-Dfile.encoding=UTF-8", "-Djava.awt.headless=true", "-cp", "../wrapper:bin/*:../GATEFiles/lib/*:../GATEFiles/bin/gate.jar:lib/*", "GateBench"]
CMD ["/in/resume.pdf"]
