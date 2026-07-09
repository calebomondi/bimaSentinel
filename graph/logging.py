import logging

logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s %(message)s")
logging.getLogger("pyrmyd").setLevel(logging.INFO)
logger = logging.getLogger("pyrmyd.nodes")