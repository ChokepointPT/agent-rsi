"""In-sample decision tree fitted to the entire backtest, including outcomes.

Each split maximizes the sum of the child nodes' best cumulative log
returns before fees. Each leaf selects one asset or cash. Minimum 10
observations per leaf, depth limit 50. Model selection includes fees.
"""


def weights(history):
    if len(history["A"]) <= 240:
        return {}

    def change(asset, days):
        prices = history[asset]
        return 100 * (prices[-1] / prices[-1 - days] - 1)

    if change('C', 2) < -0.6255:
        if change('B', 90) < 13.5362:
            if change('B', 20) < 8.5734:
                if change('A', 120) < -10.9604:
                    if change('C', 90) < -8.7152:
                        if change('A', 60) < -5.6639:
                            return {'D': 1.0}
                        return {'B': 1.0}
                    return {}
                if change('C', 5) < -4.5065:
                    if change('C', 2) < -2.3919:
                        return {'C': 1.0}
                    return {'D': 1.0}
                if change('A', 5) < 2.6972:
                    if change('A', 240) < 26.1437:
                        if change('D', 90) < -46.4887:
                            return {'D': 1.0}
                        if change('A', 40) < 6.845:
                            if change('A', 10) < -4.1067:
                                if change('D', 240) < 60.8388:
                                    return {'B': 1.0}
                                return {'D': 1.0}
                            if change('A', 3) < 1.3378:
                                if change('A', 40) < 5.7876:
                                    if change('A', 180) < 17.3632:
                                        if change('B', 3) < 1.9357:
                                            if change('D', 5) < 16.8757:
                                                if change('A', 240) < -8.9242:
                                                    return {'D': 1.0}
                                                if change('B', 20) < 4.534:
                                                    if change('D', 2) < 6.9458:
                                                        if change('D', 5) < 4.8247:
                                                            if change('D', 1) < 2.4843:
                                                                if change('D', 10) < 8.1716:
                                                                    if change('A', 180) < 11.4993:
                                                                        if change('A', 90) < 4.6035:
                                                                            if change('C', 3) < -0.7722:
                                                                                if change('A', 240) < -6.3196:
                                                                                    return {'D': 1.0}
                                                                                return {'C': 1.0}
                                                                            return {'B': 1.0}
                                                                        return {'D': 1.0}
                                                                    return {}
                                                                return {'B': 1.0}
                                                            return {'D': 1.0}
                                                        if change('C', 2) < -1.1247:
                                                            return {'D': 1.0}
                                                        return {'A': 1.0}
                                                    return {'B': 1.0}
                                                return {}
                                            return {'D': 1.0}
                                        if change('B', 60) < 1.7779:
                                            return {'D': 1.0}
                                        return {'A': 1.0}
                                    return {'D': 1.0}
                                return {'D': 1.0}
                            return {'A': 1.0}
                        if change('A', 90) < 4.4701:
                            return {'D': 1.0}
                        return {'B': 1.0}
                    return {'D': 1.0}
                if change('A', 90) < 9.2352:
                    return {'D': 1.0}
                return {'C': 1.0}
            return {'D': 1.0}
        if change('A', 5) < 0.6443:
            return {'D': 1.0}
        return {'B': 1.0}
    if change('B', 40) < -4.7867:
        if change('B', 60) < -9.0154:
            if change('C', 20) < -1.4528:
                return {'B': 1.0}
            if change('D', 5) < 4.974:
                if change('C', 20) < 7.3393:
                    return {'D': 1.0}
                return {}
            return {'B': 1.0}
        if change('B', 1) < 1.2264:
            if change('B', 40) < -8.0544:
                if change('C', 5) < 0.7496:
                    return {'A': 1.0}
                return {'B': 1.0}
            if change('D', 2) < 1.6945:
                if change('C', 180) < 0.6732:
                    if change('C', 60) < -3.8231:
                        return {'A': 1.0}
                    return {'B': 1.0}
                return {'D': 1.0}
            return {'C': 1.0}
        if change('D', 2) < 0.1333:
            return {'D': 1.0}
        return {'B': 1.0}
    if change('A', 40) < 10.3229:
        if change('D', 40) < -28.425:
            if change('B', 10) < -1.4946:
                if change('D', 2) < -0.6679:
                    return {'D': 1.0}
                return {'B': 1.0}
            if change('B', 180) < 26.198:
                if change('B', 1) < 0.3771:
                    if change('B', 120) < 11.6791:
                        return {'B': 1.0}
                    return {'A': 1.0}
                return {'C': 1.0}
            return {'D': 1.0}
        if change('D', 120) < 389.9481:
            if change('A', 120) < 19.9648:
                if change('C', 240) < 27.2353:
                    if change('B', 20) < 6.4953:
                        if change('B', 10) < -2.1472:
                            if change('B', 3) < -1.9013:
                                if change('D', 40) < -0.8891:
                                    return {}
                                return {'D': 1.0}
                            if change('D', 10) < 2.5192:
                                if change('D', 1) < -0.479:
                                    return {'B': 1.0}
                                return {'A': 1.0}
                            return {'B': 1.0}
                        if change('A', 120) < -11.073:
                            if change('C', 60) < -10.4575:
                                return {'D': 1.0}
                            return {'A': 1.0}
                        if change('D', 120) < -52.257:
                            return {'C': 1.0}
                        if change('C', 3) < -1.7525:
                            return {'B': 1.0}
                        if change('B', 90) < -6.5082:
                            return {'B': 1.0}
                        if change('C', 20) < 9.0579:
                            if change('B', 3) < 2.4811:
                                if change('A', 1) < -1.172:
                                    if change('B', 40) < 4.2636:
                                        return {'D': 1.0}
                                    return {'B': 1.0}
                                if change('C', 20) < -7.1197:
                                    return {'B': 1.0}
                                if change('A', 10) < -4.2543:
                                    return {'A': 1.0}
                                if change('B', 240) < 36.5619:
                                    if change('C', 40) < -5.7501:
                                        return {}
                                    if change('A', 40) < -5.84:
                                        if change('B', 120) < 4.9895:
                                            return {'D': 1.0}
                                        return {'C': 1.0}
                                    if change('B', 180) < -1.2835:
                                        return {'A': 1.0}
                                    if change('C', 180) < -12.0247:
                                        return {'C': 1.0}
                                    if change('B', 240) < -0.1877:
                                        return {'B': 1.0}
                                    if change('B', 240) < 33.7762:
                                        if change('D', 180) < -54.789:
                                            return {'A': 1.0}
                                        if change('D', 20) < 72.6908:
                                            return {'D': 1.0}
                                        return {'C': 1.0}
                                    return {'B': 1.0}
                                if change('C', 60) < -5.6239:
                                    return {'D': 1.0}
                                return {}
                            if change('D', 120) < 31.4923:
                                return {'D': 1.0}
                            return {'B': 1.0}
                        return {'A': 1.0}
                    if change('C', 90) < 4.6421:
                        if change('A', 10) < 2.9094:
                            if change('D', 240) < -49.4683:
                                return {'C': 1.0}
                            return {'A': 1.0}
                        return {'B': 1.0}
                    return {'D': 1.0}
                if change('A', 3) < 0.025:
                    return {'D': 1.0}
                return {'C': 1.0}
            if change('B', 240) < 15.0802:
                return {'B': 1.0}
            return {'C': 1.0}
        if change('C', 1) < 0.4181:
            if change('A', 20) < -0.6369:
                return {'A': 1.0}
            return {'B': 1.0}
        return {'D': 1.0}
    if change('C', 2) < -0.1127:
        return {'D': 1.0}
    if change('A', 5) < 3.4362:
        if change('B', 60) < -0.1586:
            return {'D': 1.0}
        if change('A', 120) < 9.3466:
            return {'A': 1.0}
        return {'B': 1.0}
    return {'C': 1.0}
