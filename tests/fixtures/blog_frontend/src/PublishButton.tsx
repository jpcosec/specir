import { useNavigate } from "react-router-dom";
import { publishPost } from "./api/client";
import { publishLegacy } from "./api/legacy";

export function PublishButton({ id }: { id: number }) {
  const navigate = useNavigate();
  const handlePublish = () => {
    publishPost(id);
    publishLegacy();
    navigate("/posts");
  };
  return <button onClick={handlePublish}>Publicar</button>;
}
