case "hello" in
    "hello") echo "match_exact" ;;
    "world") echo "no" ;;
esac
case "unknown" in
    "a") echo "no" ;;
    *) echo "default_match" ;;
esac
