SELECT 
    Orders.OrderID,
    Orders.OrderDate,
    Orders.RequiredDate,
    Orders.ShippedDate,
    Orders.ShipVia,
    Orders.Freight,
    Orders.ShipName,
    Orders.ShipAddress,
    Orders.ShipCity,
    Orders.ShipRegion,
    Orders.ShipPostalCode,
    Orders.ShipCountry,
    Customers.CustomerID,
    Customers.CompanyName AS CustomerName,
    Customers.ContactName AS CustomerContact,
    Customers.ContactTitle AS CustomerTitle,
    Customers.Address AS CustomerAddress,
    Customers.City AS CustomerCity,
    Customers.Region AS CustomerRegion,
    Customers.PostalCode AS CustomerPostalCode,
    Customers.Country AS CustomerCountry,
    Employees.EmployeeID,
    Employees.LastName AS EmployeeLastName,
    Employees.FirstName AS EmployeeFirstName,
    Employees.Title AS EmployeeTitle,
    Employees.BirthDate AS EmployeeBirthDate,
    Employees.HireDate AS EmployeeHireDate,
    Employees.Address AS EmployeeAddress,
    Employees.City AS EmployeeCity,
    Employees.Region AS EmployeeRegion,
    Employees.PostalCode AS EmployeePostalCode,
    Employees.Country AS EmployeeCountry,
    Products.ProductID,
    Products.ProductName,
    Products.SupplierID,
    Products.CategoryID,
    Products.QuantityPerUnit,
    Products.UnitPrice,
    Products.UnitsInStock,
    Products.UnitsOnOrder,
    Products.ReorderLevel,
    Products.Discontinued,
    [dbo].[Order Details].Quantity AS OrderDetailQuantity,
    [dbo].[Order Details].UnitPrice AS OrderDetailUnitPrice,
    [dbo].[Order Details].Discount AS OrderDetailDiscount
FROM 
    Orders
INNER JOIN 
    Customers ON Orders.CustomerID = Customers.CustomerID
INNER JOIN 
    Employees ON Orders.EmployeeID = Employees.EmployeeID
INNER JOIN 
    [dbo].[Order Details] ON Orders.OrderID = [dbo].[Order Details].OrderID
INNER JOIN 
    Products ON [dbo].[Order Details].ProductID = Products.ProductID
