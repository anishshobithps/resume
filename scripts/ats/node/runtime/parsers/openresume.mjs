import { parseResumeFromPdf } from "../dist/openresume.mjs";
import { fieldsResult, present } from "../fields.mjs";

const skillsOf = ({ featuredSkills, descriptions }) =>
  present([...featuredSkills.map(({ skill }) => skill), ...descriptions]);

export const parse = async (path) => {
  const { profile, workExperiences, educations, projects, skills } = await parseResumeFromPdf(path);
  return fieldsResult({
    name: profile.name,
    email: profile.email,
    links: present([profile.url]),
    schools: present(educations.map(({ school }) => school)),
    degrees: present(educations.map(({ degree }) => degree)),
    titles: present(workExperiences.map(({ jobTitle }) => jobTitle)),
    companies: present(workExperiences.map(({ company }) => company)),
    dates: present([...educations, ...workExperiences, ...projects].map(({ date }) => date)),
    projects: present(projects.map(({ project }) => project)),
    skills: skillsOf(skills),
  });
};
