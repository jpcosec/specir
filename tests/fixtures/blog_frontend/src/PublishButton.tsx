import { Link, useNavigate } from "react-router-dom";
import { publishPost } from "./api/client";
import { publishLegacy } from "./api/legacy";

export function PublishButton({ id }: { id: number }) {
  const navigate = useNavigate();
  const handlePublish = () => {
    publishPost(id);
    publishLegacy();
    navigate("/posts");
  };
  return (
    <>
      <button data-testid="publish-button" aria-label="Publicar" onClick={handlePublish}>Publicar</button>
      <Link to="/posts">Posts</Link>
    </>
  );
}
