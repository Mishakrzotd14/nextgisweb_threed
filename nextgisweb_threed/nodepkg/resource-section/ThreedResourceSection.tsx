import { Button } from "@nextgisweb/gui/antd";
import { route } from "@nextgisweb/pyramid/api";
import { gettext } from "@nextgisweb/pyramid/i18n";
import type { ResourceSection } from "@nextgisweb/resource/resource-section/type";

import View3DIcon from "@nextgisweb/icon/mdi/rotate-3d-variant";

const ThreedResourceSection: ResourceSection = ({ resourceData }) => {
  if (resourceData.resource.cls !== "threed_scene") return null;

  return (
    <Button
      type="primary"
      icon={<View3DIcon />}
      href={route("threed.display", resourceData.resource.id).url()}
      target="_blank"
    >
      {gettext("Open 3D viewer")}
    </Button>
  );
};

ThreedResourceSection.displayName = "ThreedResourceSection";

export default ThreedResourceSection;
