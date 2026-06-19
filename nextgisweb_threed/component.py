from nextgisweb.env import Component


class ThreedComponent(Component):
    def setup_pyramid(self, config):
        from . import api, view  # NOQA

        api.setup_pyramid(self, config)
        view.setup_pyramid(self, config)
