import { publishPost } from "./api/client";
import { publishLegacy } from "./api/legacy";

export function PublishButton({ id }: { id: number }) {
  const handlePublish = () => {
    publishPost(id);
    publishLegacy();
  };
  return <button data-testid="publish-button" aria-label="Publicar" onClick={handlePublish}>Publicar</button>;
}
