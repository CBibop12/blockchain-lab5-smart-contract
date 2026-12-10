pragma solidity 0.8.30;
contract GreetingContract {
string public greet;
constructor(string memory name) {
require(bytes(name).length > 0, "name can't be empty");
greet = string.concat("Hello, my name is "
, name);
}
}