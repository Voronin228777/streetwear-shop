from .models import Order, OrderAccess


def get_order_for_user(order_id, user):
    try:
        return Order.objects.get(pk=order_id, customer=user)
    except Order.DoesNotExist:
        pass

    access = OrderAccess.objects.filter(order_id=order_id, user=user).first()
    if access:
        return access.order

    return None