
export const isResumeFile = (file: File) =>
  /\.(pdf|docx)$/i.test(file.name) &&
  file.size <= 10 * 1024 * 1024;
