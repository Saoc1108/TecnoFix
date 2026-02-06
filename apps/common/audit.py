import logging
log = logging.getLogger("tecnofix.audit")
def log_change(entity, entity_id, action, user, extra=None):
    log.info("%s#%s %s by user=%s extra=%s", entity, entity_id, action, getattr(user,'id',None), extra or {})
