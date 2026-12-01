#!/usr/bin/env python3
import random
import threading
import time
from pymodbus.datastore import ModbusSequentialDataBlock, ModbusSlaveContext, ModbusServerContext
from pymodbus.server import StartTcpServer


def update_registers(context):
    while True:
        context[0].setValues(3, 0, [1, random.randint(120, 150), random.randint(495, 505)])
        time.sleep(2)


def main():
    store = ModbusSlaveContext(hr=ModbusSequentialDataBlock(0, [1, 135, 500] + [0] * 50))
    context = ModbusServerContext(slaves=store, single=True)
    threading.Thread(target=update_registers, args=(context,), daemon=True).start()
    print("[PLC] Filling Line Modbus TCP Server listening on 0.0.0.0:502", flush=True)
    StartTcpServer(context=context, address=("0.0.0.0", 502))


if __name__ == "__main__":
    main()
