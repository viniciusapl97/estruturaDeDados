#include <iostream>
#include <string>

// 1. Struct
struct ItemCompra {
    bool comprado;
    std::string nome;
    int quantidade;
};

int main() {
    // Definindo o tamanho da nossa lista
    const int TAMANHO_LISTA = 3;

    // 2. Criando o Array de struct para a lista de compras
    ItemCompra lista[TAMANHO_LISTA];

    // Populando o array com alguns itens de exemplo
    lista[0] = {true, "Mamão", 5};
    lista[1] = {false, "Leite", 2};
    lista[2] = {false, "Pão de Forma", 1};

    // 3. Exibindo a lista na tela
    std::cout << "--- Lista de Compras ---\n";
    
    for (int i = 0; i < TAMANHO_LISTA; i++) {
        // Formata a saída para mostrar [X] se estiver comprado, ou [ ] se não estiver
        std::string status = lista[i].comprado ? "[X] Comprado" : "[ ] Pendente  ";
        
        std::cout << status 
                  << " | Qtd: " << lista[i].quantidade 
                  << " | Produto: " << lista[i].nome 
                  << "\n";
    }

    return 0;
}