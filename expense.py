import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.LocalDate;
import java.time.YearMonth;
import java.time.format.DateTimeParseException;
import java.util.*;
import java.util.stream.Collectors;

public class ExpenseTracker {

    private static final String DATA_FILE = "expenses.csv";
    private static final Scanner scanner = new Scanner(System.in);
    private static final List<Expense> expenses = new ArrayList<>();
    private static int nextId = 1;

    public static void main(String[] args) {
        loadExpenses();
        System.out.println("=== Pure Java Expense Tracker ===");

        boolean running = true;
        while (running) {
            printMenu();
            String choice = scanner.nextLine().trim();

            switch (choice) {
                case "1":
                    addExpense();
                    break;
                case "2":
                    viewExpenses(expenses);
                    break;
                case "3":
                    filterExpenses();
                    break;
                case "4":
                    viewSummary();
                    break;
                case "5":
                    deleteExpense();
                    break;
                case "6":
                    saveExpenses();
                    System.out.println("Data saved. Goodbye!");
                    running = false;
                    break;
                default:
                    System.out.println("Invalid option. Please choose 1-6.");
            }
        }
    }

    private static void printMenu() {
        System.out.println("\n--- Main Menu ---");
        System.out.println("1. Add Expense");
        System.out.println("2. View All Expenses");
        System.out.println("3. Filter Expenses (Category / Month)");
        System.out.println("4. View Spending Summary");
        System.out.println("5. Delete Expense");
        System.out.println("6. Save & Exit");
        System.out.print("Select an option: ");
    }

    private static void addExpense() {
        System.out.println("\n--- Add New Expense ---");

        double amount = readPositiveDouble("Amount ($): ");

        System.out.print("Category (e.g., Food, Transport, Utilities, Entertainment): ");
        String category = scanner.nextLine().trim();
        if (category.isEmpty()) category = "Uncategorized";

        System.out.print("Description: ");
        String description = scanner.nextLine().trim();
        if (description.isEmpty()) description = "-";

        LocalDate date = readDate("Date (YYYY-MM-DD, press Enter for today): ");

        Expense expense = new Expense(nextId++, date, category, description, amount);
        expenses.add(expense);
        saveExpenses();
        System.out.println("Added: " + expense);
    }

    private static void viewExpenses(List<Expense> list) {
        System.out.println("\n--- Expenses ---");
        if (list.isEmpty()) {
            System.out.println("No expenses found.");
            return;
        }

        List<Expense> sorted = new ArrayList<>(list);
        sorted.sort(Comparator.comparing(Expense::getDate).reversed().thenComparing(Expense::getId));

        System.out.printf("%-4s | %-10s | %-15s | %-25s | %10s%n",
                "ID", "Date", "Category", "Description", "Amount");
        System.out.println("----------------------------------------------------------------------------");

        double total = 0;
        for (Expense e : sorted) {
            System.out.printf("%-4d | %-10s | %-15s | %-25s | $%9.2f%n",
                    e.getId(),
                    e.getDate(),
                    truncate(e.getCategory(), 15),
                    truncate(e.getDescription(), 25),
                    e.getAmount());
            total += e.getAmount();
        }
        System.out.println("----------------------------------------------------------------------------");
        System.out.printf("Total (%d items): $%.2f%n", sorted.size(), total);
    }

    private static void filterExpenses() {
        System.out.println("\nFilter by: 1) Category  2) Month (YYYY-MM)");
        System.out.print("Choice: ");
        String choice = scanner.nextLine().trim();

        if ("1".equals(choice)) {
            System.out.print("Enter category name: ");
            String cat = scanner.nextLine().trim().toLowerCase();
            List<Expense> filtered = expenses.stream()
                    .filter(e -> e.getCategory().toLowerCase().contains(cat))
                    .collect(Collectors.toList());
            viewExpenses(filtered);
        } else if ("2".equals(choice)) {
            System.out.print("Enter month (YYYY-MM): ");
            String input = scanner.nextLine().trim();
            try {
                YearMonth ym = YearMonth.parse(input);
                List<Expense> filtered = expenses.stream()
                        .filter(e -> YearMonth.from(e.getDate()).equals(ym))
                        .collect(Collectors.toList());
                viewExpenses(filtered);
            } catch (DateTimeParseException e) {
                System.out.println("Invalid month format. Expected YYYY-MM.");
            }
        } else {
            System.out.println("Invalid filter choice.");
        }
    }

    private static void viewSummary() {
        System.out.println("\n--- Spending Summary by Category ---");
        if (expenses.isEmpty()) {
            System.out.println("No expenses recorded yet.");
            return;
        }

        double grandTotal = expenses.stream().mapToDouble(Expense::getAmount).sum();
        Map<String, Double> byCategory = new TreeMap<>(String.CASE_INSENSITIVE_ORDER);

        for (Expense e : expenses) {
            byCategory.merge(e.getCategory(), e.getAmount(), Double::sum);
        }

        System.out.printf("%-20s | %12s | %8s%n", "Category", "Total", "Share");
        System.out.println("------------------------------------------------");
        for (Map.Entry<String, Double> entry : byCategory.entrySet()) {
            double pct = (grandTotal > 0) ? (entry.getValue() / grandTotal) * 100 : 0;
            System.out.printf("%-20s | $%11.2f | %6.1f%%%n",
                    truncate(entry.getKey(), 20), entry.getValue(), pct);
        }
        System.out.println("------------------------------------------------");
        System.out.printf("%-20s | $%11.2f |  100.0%%%n", "GRAND TOTAL", grandTotal);
    }

    private static void deleteExpense() {
        viewExpenses(expenses);
        if (expenses.isEmpty()) return;

        System.out.print("\nEnter ID of expense to delete (or 0 to cancel): ");
        try {
            int id = Integer.parseInt(scanner.nextLine().trim());
            if (id == 0) return;

            boolean removed = expenses.removeIf(e -> e.getId() == id);
            if (removed) {
                saveExpenses();
                System.out.println("Expense #" + id + " deleted.");
            } else {
                System.out.println("No expense found with ID #" + id);
            }
        } catch (NumberFormatException e) {
            System.out.println("Invalid ID.");
        }
    }

    // --- Input Helpers ---

    private static double readPositiveDouble(String prompt) {
        while (true) {
            System.out.print(prompt);
            try {
                double val = Double.parseDouble(scanner.nextLine().trim());
                if (val > 0) return val;
                System.out.println("Amount must be greater than 0.");
            } catch (NumberFormatException e) {
                System.out.println("Please enter a valid number.");
            }
        }
    }

    private static LocalDate readDate(String prompt) {
        while (true) {
            System.out.print(prompt);
            String input = scanner.nextLine().trim();
            if (input.isEmpty()) return LocalDate.now();
            try {
                return LocalDate.parse(input);
            } catch (DateTimeParseException e) {
                System.out.println("Invalid date format. Please use YYYY-MM-DD.");
            }
        }
    }

    private static String truncate(String text, int maxLen) {
        if (text.length() <= maxLen) return text;
        return text.substring(0, maxLen - 3) + "...";
    }

    // --- CSV Persistence ---

    private static void saveExpenses() {
        Path path = Paths.get(DATA_FILE);
        try (BufferedWriter writer = Files.newBufferedWriter(path, StandardCharsets.UTF_8)) {
            writer.write("id,date,category,description,amount");
            writer.newLine();
            for (Expense e : expenses) {
                writer.write(String.format(Locale.US, "%d,%s,%s,%s,%.2f",
                        e.getId(),
                        e.getDate(),
                        escapeCsv(e.getCategory()),
                        escapeCsv(e.getDescription()),
                        e.getAmount()));
                writer.newLine();
            }
        } catch (IOException e) {
            System.err.println("Error saving expenses: " + e.getMessage());
        }
    }

    private static void loadExpenses() {
        Path path = Paths.get(DATA_FILE);
        if (!Files.exists(path)) return;

        try (BufferedReader reader = Files.newBufferedReader(path, StandardCharsets.UTF_8)) {
            String line = reader.readLine(); // skip header
            int maxId = 0;
            while ((line = reader.readLine()) != null) {
                if (line.trim().isEmpty()) continue;
                List<String> cols = parseCsvLine(line);
                if (cols.size() == 5) {
                    int id = Integer.parseInt(cols.get(0));
                    LocalDate date = LocalDate.parse(cols.get(1));
                    String category = cols.get(2);
                    String description = cols.get(3);
                    double amount = Double.parseDouble(cols.get(4));
                    expenses.add(new Expense(id, date, category, description, amount));
                    if (id > maxId) maxId = id;
                }
            }
            nextId = maxId + 1;
        } catch (Exception e) {
            System.err.println("Warning: Could not fully load " + DATA_FILE + " (" + e.getMessage() + ")");
        }
    }

    private static String escapeCsv(String value) {
        if (value.contains(",") || value.contains("\"") || value.contains("\n")) {
            return "\"" + value.replace("\"", "\"\"") + "\"";
        }
        return value;
    }

    private static List<String> parseCsvLine(String line) {
        List<String> result = new ArrayList<>();
        StringBuilder current = new StringBuilder();
        boolean inQuotes = false;

        for (int i = 0; i < line.length(); i++) {
            char c = line.charAt(i);
            if (inQuotes) {
                if (c == '"') {
                    if (i + 1 < line.length() && line.charAt(i + 1) == '"') {
                        current.append('"');
                        i++;
                    } else {
                        inQuotes = false;
                    }
                } else {
                    current.append(c);
                }
            } else {
                if (c == '"') {
                    inQuotes = true;
                } else if (c == ',') {
                    result.add(current.toString());
                    current.setLength(0);
                } else {
                    current.append(c);
                }
            }
        }
        result.add(current.toString());
        return result;
    }

    // --- Domain Model ---

    static class Expense {
        private final int id;
        private final LocalDate date;
        private final String category;
        private final String description;
        private final double amount;

        public Expense(int id, LocalDate date, String category, String description, double amount) {
            this.id = id;
            this.date = date;
            this.category = category;
            this.description = description;
            this.amount = amount;
        }

        public int getId() { return id; }
        public LocalDate getDate() { return date; }
        public String getCategory() { return category; }
        public String getDescription() { return description; }
        public double getAmount() { return amount; }

        @Override
        public String toString() {
            return String.format("#%d [%s] %s - %s: $%.2f", id, date, category, description, amount);
        }
    }
}