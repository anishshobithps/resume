const [name, pdf] = process.argv.slice(2);

const attempt = async () => {
  try {
    const { parse } = await import(`./parsers/${name}.mjs`);
    return await parse(pdf);
  } catch (error) {
    return { kind: "error", error: String(error?.message ?? error) };
  }
};

process.send(await attempt());
