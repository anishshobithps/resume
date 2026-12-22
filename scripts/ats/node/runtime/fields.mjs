const EMPTY = {
  name: "",
  email: "",
  links: [],
  schools: [],
  degrees: [],
  titles: [],
  companies: [],
  dates: [],
  projects: [],
  skills: [],
};

export const present = (values) => values.filter(Boolean);

export const lines = (text = "") => present(text.split("\n").map((line) => line.trim()));

export const fieldsResult = (values) => ({
  kind: "fields",
  supported: Object.keys(values),
  fields: { ...EMPTY, ...values },
});
