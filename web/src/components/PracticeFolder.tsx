/** The files every Bash script starts with: fresh each run, so there is nothing here to break. */
export function PracticeFolder({ files }: { files: { path: string; text: string }[] }) {
  if (files.length === 0) return null;
  return (
    <details className="wb-folder">
      <summary>Your practice folder ({files.length} files)</summary>
      <p>
        Every script starts in this folder, with these files as new, and cannot reach anything else on your computer.
      </p>
      {files.map((f) => (
        <details key={f.path} className="wb-file">
          <summary>{f.path}</summary>
          <pre>{f.text}</pre>
        </details>
      ))}
    </details>
  );
}
